from datetime import datetime, time
from decimal import Decimal
from urllib.parse import urlparse

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from listings.models import Listing, ListingStatus
from scheduling.models import SlotBlock

from payments.services import reserve_secure_funds_for_deal

from .models import Deal, DealSource, DealStatus, DealStatusHistory, PaymentMethod, Tenant
from .services import log_deal_created


def _price_per_day(listing: Listing) -> Decimal:
    characteristics = listing.characteristics if isinstance(listing.characteristics, dict) else {}
    raw = str(characteristics.get('price_per_day', '')).strip()
    digits = ''.join(ch for ch in raw if ch.isdigit())
    if not digits:
        return Decimal('0')
    return Decimal(digits)


class AgentGuestPayloadSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=255)
    birth_date = serializers.DateField(required=False, allow_null=True)
    passport_series = serializers.CharField(max_length=32)
    passport_number = serializers.CharField(max_length=32)
    passport_issued_by = serializers.CharField(max_length=255)
    passport_issued_date = serializers.DateField()


class AgentDealCreateSerializer(serializers.Serializer):
    listing_slug = serializers.CharField()
    check_in_date = serializers.DateField()
    check_out_date = serializers.DateField()
    residents_count = serializers.IntegerField(min_value=1, max_value=20, default=1)
    contact_phone = serializers.CharField(max_length=20)
    contact_email = serializers.EmailField(required=False, allow_blank=True)
    use_secure_deal = serializers.BooleanField(required=False, default=True)
    guests = AgentGuestPayloadSerializer(many=True)
    booking_note = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        request = self.context['request']
        if not hasattr(request.user, 'agent_profile'):
            raise serializers.ValidationError('Доступ только для роли агента')

        slug = attrs['listing_slug'].strip()
        try:
            listing = Listing.objects.select_related('owner', 'branch').get(slug=slug)
        except Listing.DoesNotExist as exc:
            raise serializers.ValidationError({'listing_slug': 'Объявление не найдено'}) from exc

        if listing.status != ListingStatus.PUBLISHED:
            raise serializers.ValidationError({'listing_slug': 'Бронирование доступно только для опубликованных объектов'})

        check_in = attrs['check_in_date']
        check_out = attrs['check_out_date']
        if check_out <= check_in:
            raise serializers.ValidationError({'check_out_date': 'Дата выезда должна быть позже даты заезда'})
        if check_in < timezone.localdate():
            raise serializers.ValidationError({'check_in_date': 'Нельзя выбрать дату в прошлом'})

        nights = (check_out - check_in).days
        min_stay = max(1, int(listing.min_stay_nights or 1))
        if nights < min_stay:
            raise serializers.ValidationError({'check_out_date': f'Минимальный срок аренды: {min_stay} сут.'})

        start_at = timezone.make_aware(datetime.combine(check_in, time.min))
        end_at = timezone.make_aware(datetime.combine(check_out, time.min))

        deal_overlap = Deal.objects.filter(
            listing=listing,
            status__in=[DealStatus.PENDING, DealStatus.CONFIRMED, DealStatus.ACTIVE],
            start_at__lt=end_at,
            end_at__gt=start_at,
        ).exists()
        if deal_overlap:
            raise serializers.ValidationError({'check_in_date': 'На выбранный диапазон уже есть бронирование'})

        slot_overlap = SlotBlock.objects.filter(
            branch=listing.branch,
            starts_at__lt=end_at,
            ends_at__gt=start_at,
        ).exists()
        if slot_overlap:
            raise serializers.ValidationError({'check_in_date': 'На выбранный диапазон недоступны слоты'})

        price_per_day = _price_per_day(listing)
        if price_per_day <= 0:
            raise serializers.ValidationError({'listing_slug': 'Не указана стоимость объекта'})

        guests = attrs.get('guests') or []
        if not guests:
            raise serializers.ValidationError({'guests': 'Добавьте хотя бы одного гостя'})

        residents_count = int(attrs.get('residents_count') or 1)
        if len(guests) != residents_count:
            raise serializers.ValidationError({'guests': f'Количество гостей должно быть ровно {residents_count}'})

        attrs['listing'] = listing
        attrs['agent_profile'] = request.user.agent_profile
        attrs['start_at'] = start_at
        attrs['end_at'] = end_at
        attrs['nights'] = nights
        attrs['total_amount'] = price_per_day * Decimal(nights)
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        listing = validated_data['listing']
        guests = validated_data['guests']
        primary_guest = guests[0]
        tenant = Tenant.objects.create(
            full_name=primary_guest['full_name'].strip(),
            phone=validated_data['contact_phone'].strip(),
            email=validated_data.get('contact_email', '').strip(),
            passport_data={
                'birth_date': primary_guest['birth_date'].isoformat() if primary_guest.get('birth_date') else '',
                'series': primary_guest['passport_series'].strip(),
                'number': primary_guest['passport_number'].strip(),
                'issued_by': primary_guest['passport_issued_by'].strip(),
                'issued_date': primary_guest['passport_issued_date'].isoformat(),
            },
            notes=validated_data.get('booking_note', '').strip(),
        )

        deal = Deal.objects.create(
            listing=listing,
            tenant=tenant,
            owner=listing.owner,
            agent=validated_data['agent_profile'],
            start_at=validated_data['start_at'],
            end_at=validated_data['end_at'],
            residents_count=validated_data['residents_count'],
            status=DealStatus.PENDING,
            payment_method=PaymentMethod.SECURE_PLATFORM if validated_data.get('use_secure_deal', True) else PaymentMethod.EXTERNAL,
            source=DealSource.AGENT,
            total_amount=validated_data['total_amount'],
            prepayment_amount=validated_data['total_amount'] if validated_data.get('use_secure_deal', True) else Decimal('0'),
            booking_note=validated_data.get('booking_note', '').strip(),
            guests_data=[
                {
                    'full_name': item['full_name'].strip(),
                    'birth_date': item['birth_date'].isoformat() if item.get('birth_date') else '',
                    'passport': {
                        'series': item['passport_series'].strip(),
                        'number': item['passport_number'].strip(),
                        'issued_by': item['passport_issued_by'].strip(),
                        'issued_date': item['passport_issued_date'].isoformat(),
                    },
                }
                for item in guests
            ],
        )

        log_deal_created(
            deal=deal,
            changed_by=self.context['request'].user,
            comment='Создание бронирования агентом',
        )

        if validated_data.get('use_secure_deal', True):
            reserve_secure_funds_for_deal(deal)
        return deal


class DealPublicSerializer(serializers.ModelSerializer):
    listing_title = serializers.CharField(source='listing.title', read_only=True)
    tenant_name = serializers.CharField(source='tenant.full_name', read_only=True)

    class Meta:
        model = Deal
        fields = (
            'id',
            'listing_title',
            'tenant_name',
            'status',
            'start_at',
            'end_at',
            'residents_count',
            'total_amount',
            'payment_method',
            'booking_note',
            'created_at',
        )


class AgentBalanceSerializer(serializers.Serializer):
    available_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    frozen_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    currency = serializers.CharField()


class CalendarDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    available = serializers.BooleanField()
    reason = serializers.CharField(allow_blank=True)
    price_per_day = serializers.DecimalField(max_digits=12, decimal_places=2)


class ListingCalendarSerializer(serializers.Serializer):
    listing_slug = serializers.CharField()
    listing_title = serializers.CharField()
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    min_stay_nights = serializers.IntegerField()
    days = CalendarDaySerializer(many=True)


class OwnerCalendarDealSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    agent_label = serializers.CharField()
    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    status = serializers.CharField()
    payment_method = serializers.CharField()
    residents_count = serializers.IntegerField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    nights = serializers.IntegerField()


class OwnerCalendarDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    deal_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list,
    )


class OwnerListingCalendarSerializer(serializers.Serializer):
    listing_slug = serializers.CharField()
    listing_title = serializers.CharField()
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    days = OwnerCalendarDaySerializer(many=True)
    deals = OwnerCalendarDealSerializer(many=True)


def _listing_kind(listing: Listing) -> str:
    if hasattr(listing, 'yachtlisting'):
        return 'yacht'
    return 'apartment'


def _price_per_day_int(listing: Listing) -> int:
    raw = str((listing.characteristics or {}).get('price_per_day', '')).strip()
    digits = ''.join(ch for ch in raw if ch.isdigit())
    if not digits:
        return 0
    try:
        return int(digits)
    except ValueError:
        return 0


def _booking_address(listing: Listing) -> str:
    characteristics = listing.characteristics if isinstance(listing.characteristics, dict) else {}
    booking_address = str(characteristics.get('booking_address', '')).strip()
    if booking_address:
        return booking_address
    if hasattr(listing, 'apartmentlisting'):
        return (listing.apartmentlisting.address or '').strip()
    return ''


def _abs_media(url: str, request) -> str:
    value = (url or '').strip()
    if not value:
        return ''
    parsed = urlparse(value)
    if parsed.scheme and parsed.netloc:
        return value
    if request is None:
        return value
    try:
        return request.build_absolute_uri(value)
    except Exception:
        return value


def _listing_photos(listing: Listing, request) -> list[str]:
    characteristics = listing.characteristics if isinstance(listing.characteristics, dict) else {}
    gallery = characteristics.get('gallery') if isinstance(characteristics.get('gallery'), dict) else {}
    detail_photos = gallery.get('detail') if isinstance(gallery.get('detail'), list) else []
    preview_photos = gallery.get('preview') if isinstance(gallery.get('preview'), list) else []
    fallback = listing.photos if isinstance(listing.photos, list) else []
    source = detail_photos or preview_photos or fallback
    return [_abs_media(item, request) for item in source if isinstance(item, str) and item.strip()]


def _user_label(user) -> str:
    if not user:
        return 'Система'
    full_name = ''
    try:
        full_name = user.get_full_name().strip()
    except Exception:
        full_name = ''
    if full_name:
        return full_name
    username = getattr(user, 'username', '') or ''
    if username:
        return username
    email = getattr(user, 'email', '') or ''
    return email or 'Пользователь'


class DealStatusHistoryItemSerializer(serializers.ModelSerializer):
    changed_by_label = serializers.SerializerMethodField()

    class Meta:
        model = DealStatusHistory
        fields = ('id', 'from_status', 'to_status', 'comment', 'changed_by_label', 'created_at')

    def get_changed_by_label(self, obj):
        return _user_label(obj.changed_by)


class DealListItemSerializer(serializers.ModelSerializer):
    listing = serializers.SerializerMethodField()

    class Meta:
        model = Deal
        fields = (
            'id',
            'status',
            'payment_method',
            'total_amount',
            'currency',
            'start_at',
            'end_at',
            'residents_count',
            'created_at',
            'listing',
        )

    def get_listing(self, obj):
        request = self.context.get('request')
        listing = obj.listing
        photos = _listing_photos(listing, request)
        return {
            'id': listing.id,
            'slug': listing.slug,
            'title': listing.title,
            'kind': _listing_kind(listing),
            'booking_address': _booking_address(listing),
            'branch_label': f'{listing.branch.name} ({listing.branch.city})',
            'price_per_day': _price_per_day_int(listing),
            'photos': photos,
            'main_photo': photos[0] if photos else '',
        }


class DealDetailSerializer(DealListItemSerializer):
    listing = serializers.SerializerMethodField()
    guests = serializers.SerializerMethodField()
    status_history = serializers.SerializerMethodField()
    tenant_contact = serializers.SerializerMethodField()

    class Meta(DealListItemSerializer.Meta):
        fields = DealListItemSerializer.Meta.fields + (
            'booking_note',
            'notes',
            'confirmed_at',
            'tenant_contact',
            'guests',
            'status_history',
        )

    def get_listing(self, obj):
        request = self.context.get('request')
        listing = obj.listing
        detail = listing.characteristics if isinstance(listing.characteristics, dict) else {}
        photos = _listing_photos(listing, request)

        yacht = None
        apartment = None
        if hasattr(listing, 'yachtlisting'):
            yacht = listing.yachtlisting
        if hasattr(listing, 'apartmentlisting'):
            apartment = listing.apartmentlisting

        return {
            'id': listing.id,
            'slug': listing.slug,
            'title': listing.title,
            'description': listing.description or '',
            'kind': _listing_kind(listing),
            'booking_address': _booking_address(listing),
            'branch_label': f'{listing.branch.name} ({listing.branch.city})',
            'category_label': listing.category.name,
            'min_stay_nights': int(listing.min_stay_nights or 1),
            'price_per_day': _price_per_day_int(listing),
            'photos': photos,
            'main_photo': photos[0] if photos else '',
            'params': {
                'yacht': {
                    'marina': yacht.marina if yacht else '',
                    'yacht_name': yacht.yacht_name if yacht else '',
                    'registration_number': yacht.registration_number if yacht else '',
                    'length_ft': str(yacht.length_ft) if yacht and yacht.length_ft is not None else '',
                    'capacity': yacht.capacity if yacht else None,
                    'cabins': yacht.cabins if yacht else None,
                } if yacht else None,
                'apartment': {
                    'address': apartment.address if apartment else '',
                    'floor': apartment.floor if apartment else None,
                    'rooms': apartment.rooms if apartment else None,
                    'area_sqm': str(apartment.area_sqm) if apartment and apartment.area_sqm is not None else '',
                } if apartment else None,
                'usage_rules': str(listing.usage_rules or ''),
                'security_deposit': str(detail.get('security_deposit', '')).strip(),
            },
        }

    def get_tenant_contact(self, obj):
        return {
            'full_name': obj.tenant.full_name,
            'phone': obj.tenant.phone,
            'email': obj.tenant.email,
        }

    def get_guests(self, obj):
        payload = obj.guests_data if isinstance(obj.guests_data, list) else []
        result = []
        for guest in payload:
            if not isinstance(guest, dict):
                continue
            passport = guest.get('passport') if isinstance(guest.get('passport'), dict) else {}
            result.append({
                'full_name': str(guest.get('full_name', '')).strip(),
                'birth_date': str(guest.get('birth_date', '')).strip(),
                'passport': {
                    'series': str(passport.get('series', '')).strip(),
                    'number': str(passport.get('number', '')).strip(),
                    'issued_by': str(passport.get('issued_by', '')).strip(),
                    'issued_date': str(passport.get('issued_date', '')).strip(),
                },
            })

        if result:
            return result

        fallback_passport = obj.tenant.passport_data if isinstance(obj.tenant.passport_data, dict) else {}
        return [{
            'full_name': obj.tenant.full_name,
            'birth_date': str(fallback_passport.get('birth_date', '')).strip(),
            'passport': {
                'series': str(fallback_passport.get('series', '')).strip(),
                'number': str(fallback_passport.get('number', '')).strip(),
                'issued_by': str(fallback_passport.get('issued_by', '')).strip(),
                'issued_date': str(fallback_passport.get('issued_date', '')).strip(),
            },
        }]

    def get_status_history(self, obj):
        queryset = obj.status_history.select_related('changed_by').all().order_by('created_at')
        return DealStatusHistoryItemSerializer(queryset, many=True).data
