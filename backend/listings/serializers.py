import re
from math import ceil
from urllib.parse import urlparse

from django.db import transaction
from django.utils.text import slugify
from rest_framework import serializers

from organizations.models import Branch

from .models import ApartmentListing, Category, Listing, ListingStatus, YachtListing

RU_TO_EN = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
    'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
    'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
    'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
}


def _transliterate_ru(value: str) -> str:
    result = []
    for char in value:
        lower = char.lower()
        result.append(RU_TO_EN.get(lower, char))
    return ''.join(result)


def _base_slug_from_title(title: str) -> str:
    transliterated = _transliterate_ru(title or '')
    base = slugify(transliterated, allow_unicode=False).strip('-') or 'listing'
    return base[:240]


def _build_unique_listing_slug(base_slug: str, exclude_pk: int | None = None) -> str:
    candidate = base_slug
    index = 2
    queryset = Listing.objects.all()
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)

    while queryset.filter(slug=candidate).exists():
        suffix = f'-{index}'
        candidate = f'{base_slug[: max(1, 240 - len(suffix))]}{suffix}'
        index += 1

    return candidate


def _is_ascii_slug(value: str) -> bool:
    return bool(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', value or ''))


class CategorySerializer(serializers.ModelSerializer):
    code = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Category
        fields = ('id', 'code', 'name', 'description', 'is_active')
        read_only_fields = ('id',)

    def _generate_code(self, name: str) -> str:
        base = slugify(name).replace('-', '_')[:24] or 'category'
        candidate = base
        index = 1
        while Category.objects.filter(code=candidate).exists():
            index += 1
            suffix = f'_{index}'
            candidate = f'{base[: max(1, 32 - len(suffix))]}{suffix}'
        return candidate

    def validate(self, attrs):
        attrs = super().validate(attrs)
        name = attrs.get('name', '').strip()
        code = attrs.get('code', '').strip()

        if not name:
            raise serializers.ValidationError({'name': 'Введите название категории'})

        if code:
            if Category.objects.filter(code=code).exists():
                raise serializers.ValidationError({'code': 'Код категории уже используется'})
            attrs['code'] = code
        else:
            attrs['code'] = self._generate_code(name)
        return attrs


class YachtDataSerializer(serializers.Serializer):
    marina = serializers.CharField(max_length=255)
    yacht_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    registration_number = serializers.CharField(max_length=64, required=False, allow_blank=True)
    length_ft = serializers.CharField(required=False, allow_blank=True)
    capacity = serializers.CharField(required=False, allow_blank=True)
    cabins = serializers.CharField(required=False, allow_blank=True)
    requires_captain = serializers.BooleanField(required=False, default=False)
    crew_included = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        attrs = super().validate(attrs)
        if not attrs.get('marina', '').strip():
            raise serializers.ValidationError({'marina': 'Укажите марину или базу'})
        return attrs


class ApartmentDataSerializer(serializers.Serializer):
    address = serializers.CharField(max_length=512)
    floor = serializers.CharField(required=False, allow_blank=True)
    rooms = serializers.CharField()
    area_sqm = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        attrs = super().validate(attrs)
        if not attrs.get('address', '').strip():
            raise serializers.ValidationError({'address': 'Укажите адрес'})
        return attrs


class ListingCreateSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=['yacht', 'apartment'])
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)
    branch_id = serializers.IntegerField()
    category_id = serializers.IntegerField()

    preview_photos = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=False,
    )
    detail_photos = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )
    use_preview_for_details = serializers.BooleanField(default=True)

    min_duration_value = serializers.IntegerField(min_value=1)
    min_duration_unit = serializers.ChoiceField(choices=['minutes', 'hours', 'days'])
    max_duration_value = serializers.IntegerField(min_value=1)
    max_duration_unit = serializers.ChoiceField(choices=['minutes', 'hours', 'days'])
    booking_step_minutes = serializers.IntegerField(min_value=1)
    booking_address = serializers.CharField(max_length=512)

    license_required = serializers.BooleanField(default=False)
    all_year_season = serializers.BooleanField(default=False)
    season_start = serializers.DateField(required=False, allow_null=True)
    season_end = serializers.DateField(required=False, allow_null=True)

    yacht = YachtDataSerializer(required=False)
    apartment = ApartmentDataSerializer(required=False)

    price_per_day = serializers.CharField()
    security_deposit = serializers.CharField(required=False, allow_blank=True)
    usage_rules = serializers.CharField(required=False, allow_blank=True)
    status_action = serializers.ChoiceField(choices=['draft', 'moderation'], default='draft')

    def _duration_to_minutes(self, value: int, unit: str) -> int:
        if unit == 'minutes':
            return value
        if unit == 'hours':
            return value * 60
        return value * 1440

    def validate(self, attrs):
        attrs = super().validate(attrs)
        owner = self.context['owner']

        branch_id = attrs['branch_id']
        category_id = attrs['category_id']

        try:
            attrs['branch'] = Branch.objects.get(pk=branch_id, owner=owner)
        except Branch.DoesNotExist as exc:
            raise serializers.ValidationError({'branch_id': 'Филиал не найден'}) from exc

        try:
            attrs['category'] = Category.objects.get(pk=category_id, is_active=True)
        except Category.DoesNotExist as exc:
            raise serializers.ValidationError({'category_id': 'Категория не найдена'}) from exc

        min_minutes = self._duration_to_minutes(attrs['min_duration_value'], attrs['min_duration_unit'])
        max_minutes = self._duration_to_minutes(attrs['max_duration_value'], attrs['max_duration_unit'])

        if min_minutes < 1440:
            raise serializers.ValidationError({'min_duration_value': 'Минимальный срок должен быть не меньше 24 часов'})
        if max_minutes <= min_minutes:
            raise serializers.ValidationError({'max_duration_value': 'Максимальный срок должен быть больше минимального'})
        if (max_minutes - min_minutes) < 1440:
            raise serializers.ValidationError({'max_duration_value': 'Диапазон должен быть не меньше 24 часов'})

        booking_step = attrs['booking_step_minutes']
        if booking_step > max_minutes:
            raise serializers.ValidationError({'booking_step_minutes': 'Шаг бронирования не должен превышать максимальный срок'})

        if attrs['kind'] == 'yacht':
            all_year = attrs.get('all_year_season', False)
            season_start = attrs.get('season_start')
            season_end = attrs.get('season_end')
            if not all_year:
                if not season_start:
                    raise serializers.ValidationError({'season_start': 'Укажите начало сезона'})
                if not season_end:
                    raise serializers.ValidationError({'season_end': 'Укажите окончание сезона'})
                if season_end < season_start:
                    raise serializers.ValidationError({'season_end': 'Окончание сезона не может быть раньше начала'})

            if 'yacht' not in attrs:
                raise serializers.ValidationError({'yacht': 'Передайте параметры яхты'})
            length_raw = attrs['yacht'].get('length_ft', '').strip()
            if length_raw:
                normalized_length = re.sub(r'\s+', '', length_raw).replace(',', '.')
                if not re.fullmatch(r'\d+(?:\.\d{1,2})?', normalized_length):
                    raise serializers.ValidationError({'yacht': {'length_ft': 'Разрешены только цифры'}})
                attrs['yacht']['length_ft'] = normalized_length
        else:
            attrs['all_year_season'] = True
            attrs['season_start'] = None
            attrs['season_end'] = None
            if 'apartment' not in attrs:
                raise serializers.ValidationError({'apartment': 'Передайте параметры квартиры'})

        attrs['price_per_day'] = re.sub(r'\s+', '', attrs['price_per_day'])
        attrs['security_deposit'] = re.sub(r'\s+', '', attrs.get('security_deposit', ''))

        if not attrs['price_per_day'].isdigit():
            raise serializers.ValidationError({'price_per_day': 'Стоимость должна содержать только цифры'})
        if attrs.get('security_deposit') and not attrs['security_deposit'].isdigit():
            raise serializers.ValidationError({'security_deposit': 'Депозит должен содержать только цифры'})

        attrs['min_minutes'] = min_minutes
        attrs['max_minutes'] = max_minutes
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        owner = self.context['owner']
        kind = validated_data['kind']
        base_slug = _base_slug_from_title(validated_data['title'])
        slug_candidate = _build_unique_listing_slug(base_slug)

        preview_photos = validated_data['preview_photos']
        detail_photos = validated_data.get('detail_photos', [])
        use_preview_for_details = validated_data.get('use_preview_for_details', True)
        if use_preview_for_details:
            detail_photos = preview_photos

        seasonality = {'all_year': True}
        if kind == 'yacht' and not validated_data.get('all_year_season'):
            seasonality = {
                'all_year': False,
                'start': str(validated_data['season_start']),
                'end': str(validated_data['season_end']),
            }

        characteristics = {
            'kind': kind,
            'price_per_day': validated_data['price_per_day'],
            'security_deposit': validated_data.get('security_deposit', ''),
            'min_duration': {
                'value': validated_data['min_duration_value'],
                'unit': validated_data['min_duration_unit'],
                'minutes': validated_data['min_minutes'],
            },
            'max_duration': {
                'value': validated_data['max_duration_value'],
                'unit': validated_data['max_duration_unit'],
                'minutes': validated_data['max_minutes'],
            },
            'booking_step_minutes': validated_data['booking_step_minutes'],
            'booking_address': validated_data['booking_address'],
            'gallery': {
                'preview': preview_photos,
                'detail': detail_photos,
                'use_preview_for_details': use_preview_for_details,
            },
            'status_action': validated_data['status_action'],
        }

        if validated_data['status_action'] == 'moderation':
            characteristics['moderation_state'] = 'pending'

        common_data = {
            'owner': owner,
            'branch': validated_data['branch'],
            'category': validated_data['category'],
            'title': validated_data['title'].strip(),
            'slug': slug_candidate,
            'description': validated_data.get('description', '').strip(),
            'status': ListingStatus.DRAFT,
            'photos': preview_photos,
            'characteristics': characteristics,
            'min_stay_nights': ceil(validated_data['min_minutes'] / 1440),
            'license_required': validated_data.get('license_required', False),
            'usage_rules': validated_data.get('usage_rules', ''),
            'seasonality': seasonality,
            'booking_step_minutes': validated_data['booking_step_minutes'],
            'allowed_durations': [],
        }

        if kind == 'yacht':
            yacht = validated_data['yacht']
            listing = YachtListing.objects.create(
                **common_data,
                marina=yacht['marina'].strip(),
                yacht_name=yacht.get('yacht_name', '').strip(),
                registration_number=yacht.get('registration_number', '').strip(),
                length_ft=yacht.get('length_ft') or None,
                capacity=int(yacht['capacity']) if yacht.get('capacity') else None,
                cabins=int(yacht['cabins']) if yacht.get('cabins') else None,
                requires_captain=yacht.get('requires_captain', False),
                crew_included=yacht.get('crew_included', False),
            )
        else:
            apartment = validated_data['apartment']
            listing = ApartmentListing.objects.create(
                **common_data,
                address=apartment['address'].strip(),
                floor=int(apartment['floor']) if apartment.get('floor') else None,
                rooms=int(apartment['rooms']),
                area_sqm=apartment.get('area_sqm') or None,
                amenities=[],
            )

        return listing


class ListingUpdateSerializer(ListingCreateSerializer):
    @transaction.atomic
    def update(self, instance, validated_data):
        kind = validated_data['kind']
        instance_kind = 'yacht' if hasattr(instance, 'yachtlisting') else 'apartment'
        if kind != instance_kind:
            raise serializers.ValidationError({'kind': 'Нельзя изменить тип объекта после создания'})

        base_slug = _base_slug_from_title(validated_data['title'])
        slug_candidate = _build_unique_listing_slug(base_slug, exclude_pk=instance.pk)

        preview_photos = validated_data['preview_photos']
        detail_photos = validated_data.get('detail_photos', [])
        use_preview_for_details = validated_data.get('use_preview_for_details', True)
        if use_preview_for_details:
            detail_photos = preview_photos

        seasonality = {'all_year': True}
        if kind == 'yacht' and not validated_data.get('all_year_season'):
            seasonality = {
                'all_year': False,
                'start': str(validated_data['season_start']),
                'end': str(validated_data['season_end']),
            }

        characteristics = {
            'kind': kind,
            'price_per_day': validated_data['price_per_day'],
            'security_deposit': validated_data.get('security_deposit', ''),
            'min_duration': {
                'value': validated_data['min_duration_value'],
                'unit': validated_data['min_duration_unit'],
                'minutes': validated_data['min_minutes'],
            },
            'max_duration': {
                'value': validated_data['max_duration_value'],
                'unit': validated_data['max_duration_unit'],
                'minutes': validated_data['max_minutes'],
            },
            'booking_step_minutes': validated_data['booking_step_minutes'],
            'booking_address': validated_data['booking_address'],
            'gallery': {
                'preview': preview_photos,
                'detail': detail_photos,
                'use_preview_for_details': use_preview_for_details,
            },
            'status_action': validated_data['status_action'],
        }

        if validated_data['status_action'] == 'moderation':
            characteristics['moderation_state'] = 'pending'

        instance.branch = validated_data['branch']
        instance.category = validated_data['category']
        instance.title = validated_data['title'].strip()
        instance.slug = slug_candidate
        instance.description = validated_data.get('description', '').strip()
        instance.status = ListingStatus.DRAFT
        instance.photos = preview_photos
        instance.characteristics = characteristics
        instance.min_stay_nights = ceil(validated_data['min_minutes'] / 1440)
        instance.license_required = validated_data.get('license_required', False)
        instance.usage_rules = validated_data.get('usage_rules', '')
        instance.seasonality = seasonality
        instance.booking_step_minutes = validated_data['booking_step_minutes']
        instance.allowed_durations = []
        instance.save(
            update_fields=[
                'branch',
                'category',
                'title',
                'slug',
                'description',
                'status',
                'photos',
                'characteristics',
                'min_stay_nights',
                'license_required',
                'usage_rules',
                'seasonality',
                'booking_step_minutes',
                'allowed_durations',
            ]
        )

        if kind == 'yacht':
            YachtListing.objects.filter(pk=instance.pk).update(
                marina=validated_data['yacht']['marina'].strip(),
                yacht_name=validated_data['yacht'].get('yacht_name', '').strip(),
                registration_number=validated_data['yacht'].get('registration_number', '').strip(),
                length_ft=validated_data['yacht'].get('length_ft') or None,
                capacity=int(validated_data['yacht']['capacity']) if validated_data['yacht'].get('capacity') else None,
                cabins=int(validated_data['yacht']['cabins']) if validated_data['yacht'].get('cabins') else None,
                requires_captain=validated_data['yacht'].get('requires_captain', False),
                crew_included=validated_data['yacht'].get('crew_included', False),
            )
        else:
            ApartmentListing.objects.filter(pk=instance.pk).update(
                address=validated_data['apartment']['address'].strip(),
                floor=int(validated_data['apartment']['floor']) if validated_data['apartment'].get('floor') else None,
                rooms=int(validated_data['apartment']['rooms']),
                area_sqm=validated_data['apartment'].get('area_sqm') or None,
            )

        instance.refresh_from_db()
        return instance


class ListingListItemSerializer(serializers.ModelSerializer):
    slug = serializers.SerializerMethodField()
    kind = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    branch_label = serializers.SerializerMethodField()
    category_label = serializers.CharField(source='category.name')
    price_per_day = serializers.SerializerMethodField()
    photos = serializers.SerializerMethodField()
    active_orders_count = serializers.SerializerMethodField()
    pending_orders_count = serializers.SerializerMethodField()

    class Meta:
        model = Listing
        fields = (
            'id',
            'slug',
            'title',
            'kind',
            'status',
            'branch_label',
            'category_label',
            'price_per_day',
            'photos',
            'active_orders_count',
            'pending_orders_count',
            'created_at',
        )

    def get_slug(self, obj):
        value = (obj.slug or '').strip()
        if value and _is_ascii_slug(value):
            return value

        base_slug = _base_slug_from_title(obj.title)
        candidate = _build_unique_listing_slug(base_slug, exclude_pk=obj.pk)

        Listing.objects.filter(pk=obj.pk).update(slug=candidate)
        obj.slug = candidate
        return candidate

    def get_kind(self, obj):
        if hasattr(obj, 'yachtlisting'):
            return 'yacht'
        return 'apartment'

    def get_status(self, obj):
        # Приоритет у фактического статуса модели, чтобы admin-обновления
        # (published/archived) не затирались старыми данными characteristics.
        if obj.status in (ListingStatus.PUBLISHED, ListingStatus.ARCHIVED):
            return obj.status

        status_action = (obj.characteristics or {}).get('status_action')
        if status_action == 'moderation':
            return 'moderation'
        if status_action == 'draft':
            return 'draft'

        moderation_state = (obj.characteristics or {}).get('moderation_state')
        if moderation_state == 'pending':
            return 'moderation'
        return obj.status

    def get_branch_label(self, obj):
        return f'{obj.branch.name} ({obj.branch.city})'

    def get_price_per_day(self, obj):
        return str((obj.characteristics or {}).get('price_per_day', ''))

    def get_photos(self, obj):
        request = self.context.get('request')

        def _to_absolute(url: str) -> str:
            if not url:
                return ''
            parsed = urlparse(url)
            if parsed.scheme and parsed.netloc:
                return url
            if request is None:
                return url
            try:
                return request.build_absolute_uri(url)
            except Exception:
                return url

        characteristics = obj.characteristics or {}
        gallery = characteristics.get('gallery') if isinstance(characteristics, dict) else None
        preview = gallery.get('preview') if isinstance(gallery, dict) else None
        source = preview if isinstance(preview, list) and preview else obj.photos
        if not isinstance(source, list):
            return []
        result = []
        for item in source:
            if not isinstance(item, str):
                continue
            cleaned = item.strip()
            if not cleaned:
                continue
            result.append(_to_absolute(cleaned))
        return result

    def get_active_orders_count(self, obj):
        value = getattr(obj, 'active_orders_count', 0)
        try:
            return max(0, int(value))
        except (TypeError, ValueError):
            return 0

    def get_pending_orders_count(self, obj):
        value = getattr(obj, 'pending_orders_count', 0)
        try:
            return max(0, int(value))
        except (TypeError, ValueError):
            return 0


class AgentBookingListingSerializer(ListingListItemSerializer):
    booking_address = serializers.SerializerMethodField()
    min_stay_nights = serializers.IntegerField()
    price_from = serializers.SerializerMethodField()
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()
    main_photo = serializers.SerializerMethodField()

    class Meta(ListingListItemSerializer.Meta):
        fields = ListingListItemSerializer.Meta.fields + (
            'booking_address',
            'min_stay_nights',
            'price_from',
            'latitude',
            'longitude',
            'main_photo',
        )

    def _price_per_day_int(self, obj) -> int:
        raw = str((obj.characteristics or {}).get('price_per_day', '')).strip()
        digits_only = re.sub(r'\D+', '', raw)
        if not digits_only:
            return 0
        try:
            return int(digits_only)
        except ValueError:
            return 0

    def get_booking_address(self, obj):
        characteristics = obj.characteristics if isinstance(obj.characteristics, dict) else {}
        booking_address = str(characteristics.get('booking_address', '')).strip()
        if booking_address:
            return booking_address
        if hasattr(obj, 'apartmentlisting'):
            return (obj.apartmentlisting.address or '').strip()
        return ''

    def get_price_from(self, obj):
        return self._price_per_day_int(obj) * max(1, int(obj.min_stay_nights or 1))

    def get_latitude(self, obj):
        latitude = getattr(obj.branch, 'latitude', None)
        if latitude is None:
            return ''
        return str(latitude)

    def get_longitude(self, obj):
        longitude = getattr(obj.branch, 'longitude', None)
        if longitude is None:
            return ''
        return str(longitude)

    def get_main_photo(self, obj):
        photos = self.get_photos(obj)
        return photos[0] if photos else ''


class ListingDetailSerializer(ListingListItemSerializer):
    description = serializers.CharField()
    branch_id = serializers.IntegerField()
    category_id = serializers.IntegerField()
    branch_info = serializers.SerializerMethodField()
    details = serializers.SerializerMethodField()

    class Meta(ListingListItemSerializer.Meta):
        fields = ListingListItemSerializer.Meta.fields + ('description', 'branch_id', 'category_id', 'branch_info', 'details')

    def get_branch_info(self, obj):
        branch = obj.branch
        return {
            'name': branch.name,
            'city': branch.city,
            'address': branch.address,
            'timezone': branch.timezone,
        }

    def get_details(self, obj):
        characteristics = obj.characteristics if isinstance(obj.characteristics, dict) else {}
        min_duration = characteristics.get('min_duration') if isinstance(characteristics.get('min_duration'), dict) else {}
        max_duration = characteristics.get('max_duration') if isinstance(characteristics.get('max_duration'), dict) else {}
        seasonality = obj.seasonality if isinstance(obj.seasonality, dict) else {}
        gallery = characteristics.get('gallery') if isinstance(characteristics.get('gallery'), dict) else {}
        preview_photos = gallery.get('preview') if isinstance(gallery.get('preview'), list) else []
        detail_photos = gallery.get('detail') if isinstance(gallery.get('detail'), list) else []

        def _clean(value, default=''):
            if value is None:
                return default
            return str(value).strip()

        def _duration_payload(payload):
            return {
                'value': payload.get('value') if payload.get('value') is not None else None,
                'unit': _clean(payload.get('unit')),
                'minutes': payload.get('minutes') if payload.get('minutes') is not None else None,
            }

        yacht_payload = None
        if hasattr(obj, 'yachtlisting'):
            yacht = obj.yachtlisting
            yacht_payload = {
                'marina': _clean(yacht.marina),
                'yacht_name': _clean(yacht.yacht_name),
                'registration_number': _clean(yacht.registration_number),
                'length_ft': _clean(yacht.length_ft),
                'capacity': yacht.capacity,
                'cabins': yacht.cabins,
                'requires_captain': bool(yacht.requires_captain),
                'crew_included': bool(yacht.crew_included),
            }

        apartment_payload = None
        if hasattr(obj, 'apartmentlisting'):
            apartment = obj.apartmentlisting
            apartment_payload = {
                'address': _clean(apartment.address),
                'floor': apartment.floor,
                'rooms': apartment.rooms,
                'area_sqm': _clean(apartment.area_sqm),
            }

        booking_address = _clean(characteristics.get('booking_address'))
        if not booking_address and apartment_payload:
            booking_address = apartment_payload.get('address') or ''

        return {
            'booking_address': booking_address,
            'min_duration': _duration_payload(min_duration),
            'max_duration': _duration_payload(max_duration),
            'booking_step_minutes': characteristics.get('booking_step_minutes'),
            'license_required': bool(obj.license_required),
            'all_year_season': bool(seasonality.get('all_year', True)),
            'season_start': _clean(seasonality.get('start'), None),
            'season_end': _clean(seasonality.get('end'), None),
            'price_per_day': _clean(characteristics.get('price_per_day')),
            'security_deposit': _clean(characteristics.get('security_deposit')),
            'usage_rules': _clean(obj.usage_rules),
            'status_action': _clean(characteristics.get('status_action', obj.status)),
            'preview_photos': preview_photos,
            'detail_photos': detail_photos,
            'use_preview_for_details': bool(gallery.get('use_preview_for_details', True)),
            'yacht': yacht_payload,
            'apartment': apartment_payload,
        }

    def get_photos(self, obj):
        request = self.context.get('request')

        def _to_absolute(url: str) -> str:
            if not url:
                return ''
            parsed = urlparse(url)
            if parsed.scheme and parsed.netloc:
                return url
            if request is None:
                return url
            try:
                return request.build_absolute_uri(url)
            except Exception:
                return url

        characteristics = obj.characteristics or {}
        gallery = characteristics.get('gallery') if isinstance(characteristics, dict) else None
        detail = gallery.get('detail') if isinstance(gallery, dict) and isinstance(gallery.get('detail'), list) else []
        preview = gallery.get('preview') if isinstance(gallery, dict) and isinstance(gallery.get('preview'), list) else []
        fallback = obj.photos if isinstance(obj.photos, list) else []
        candidates = [detail, preview, fallback]
        source = max(candidates, key=lambda item: len(item)) if candidates else []
        if not isinstance(source, list):
            return []
        result = []
        for item in source:
            if not isinstance(item, str):
                continue
            cleaned = item.strip()
            if not cleaned:
                continue
            result.append(_to_absolute(cleaned))
        return result
