from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.db.models import Q
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from listings.models import Listing, ListingStatus
from listings.serializers import ListingDetailSerializer
from scheduling.models import SlotBlock

from payments.services import cancel_reserved_funds_for_deal, confirm_reserved_funds_for_deal, get_or_create_agent_balance

from .models import Deal, DealStatus, PaymentMethod
from .services import set_deal_status
from .serializers import (
    AgentBalanceSerializer,
    AgentDealCreateSerializer,
    DealDetailSerializer,
    DealListItemSerializer,
    DealPublicSerializer,
    ListingCalendarSerializer,
    OwnerListingCalendarSerializer,
)


def _agent_profile(request):
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return None
    return getattr(user, 'agent_profile', None)


def _owner_profile(request):
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return None
    return getattr(user, 'owner_profile', None)


def _listing_price_per_day(listing: Listing) -> Decimal:
    characteristics = listing.characteristics if isinstance(listing.characteristics, dict) else {}
    raw = str(characteristics.get('price_per_day', '')).strip()
    digits = ''.join(ch for ch in raw if ch.isdigit())
    if not digits:
        return Decimal('0')
    return Decimal(digits)


def _agent_label_from_deal(deal: Deal) -> str:
    agent = getattr(deal, 'agent', None)
    if not agent:
        return 'Без агента'
    user = getattr(agent, 'user', None)
    if not user:
        return 'Без агента'
    full_name = ''
    try:
        full_name = user.get_full_name().strip()
    except Exception:
        full_name = ''
    if full_name:
        return full_name
    username = str(getattr(user, 'username', '') or '').strip()
    if username:
        return username
    email = str(getattr(user, 'email', '') or '').strip()
    if email:
        return email
    tenant = getattr(deal, 'tenant', None)
    if tenant and str(getattr(tenant, 'full_name', '') or '').strip():
        return str(tenant.full_name).strip()
    return 'Без агента'


def _visible_agent_listing_queryset():
    return Listing.objects.select_related(
        'branch',
        'owner',
        'apartmentlisting',
        'yachtlisting',
    ).filter(status=ListingStatus.PUBLISHED)


def _deal_base_queryset():
    return Deal.objects.select_related(
        'listing',
        'listing__branch',
        'listing__category',
        'listing__apartmentlisting',
        'listing__yachtlisting',
        'tenant',
        'owner',
        'agent',
    ).prefetch_related('status_history__changed_by')


class AgentListingDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ListingDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return _visible_agent_listing_queryset()

    def retrieve(self, request, *args, **kwargs):
        if _agent_profile(request) is None:
            return Response({'detail': 'Доступ только для роли агента'}, status=status.HTTP_403_FORBIDDEN)
        return super().retrieve(request, *args, **kwargs)


class AgentListingCalendarView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, slug):
        if _agent_profile(request) is None:
            return Response({'detail': 'Доступ только для роли агента'}, status=status.HTTP_403_FORBIDDEN)

        try:
            listing = _visible_agent_listing_queryset().get(slug=slug)
        except Listing.DoesNotExist:
            return Response({'detail': 'Объявление не найдено'}, status=status.HTTP_404_NOT_FOUND)

        today = timezone.localdate()
        try:
            year = int(request.query_params.get('year', today.year))
            month = int(request.query_params.get('month', today.month))
        except (TypeError, ValueError):
            return Response({'detail': 'Некорректные параметры year/month'}, status=status.HTTP_400_BAD_REQUEST)
        if month < 1 or month > 12:
            return Response({'detail': 'Месяц должен быть в диапазоне 1..12'}, status=status.HTTP_400_BAD_REQUEST)

        month_start = date(year, month, 1)
        if month == 12:
            next_month = date(year + 1, 1, 1)
        else:
            next_month = date(year, month + 1, 1)
        days_total = (next_month - month_start).days

        interval_start = timezone.make_aware(datetime.combine(month_start, time.min))
        interval_end = timezone.make_aware(datetime.combine(next_month, time.min))

        busy_ranges = list(
            Deal.objects.filter(
                listing=listing,
                status__in=[DealStatus.PENDING, DealStatus.CONFIRMED, DealStatus.ACTIVE],
                start_at__lt=interval_end,
                end_at__gt=interval_start,
            ).values_list('start_at', 'end_at')
        )
        blocked_ranges = list(
            SlotBlock.objects.filter(
                Q(unit__listing=listing) | Q(branch=listing.branch),
                starts_at__lt=interval_end,
                ends_at__gt=interval_start,
            ).values_list('starts_at', 'ends_at')
        )

        price = _listing_price_per_day(listing)
        days = []
        for offset in range(days_total):
            current_date = month_start + timedelta(days=offset)
            day_start = timezone.make_aware(datetime.combine(current_date, time.min))
            day_end = day_start + timedelta(days=1)

            in_past = current_date < today
            occupied = any(start < day_end and end > day_start for start, end in busy_ranges)
            blocked = any(start < day_end and end > day_start for start, end in blocked_ranges)
            available = not in_past and not occupied and not blocked

            reason = ''
            if in_past:
                reason = 'past'
            elif occupied:
                reason = 'booked'
            elif blocked:
                reason = 'blocked'

            days.append({
                'date': current_date,
                'available': available,
                'reason': reason,
                'price_per_day': price,
            })

        payload = {
            'listing_slug': listing.slug,
            'listing_title': listing.title,
            'year': year,
            'month': month,
            'min_stay_nights': max(1, int(listing.min_stay_nights or 1)),
            'days': days,
        }
        serializer = ListingCalendarSerializer(payload)
        return Response(serializer.data)


class OwnerListingCalendarView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, slug):
        owner_profile = _owner_profile(request)
        if owner_profile is None:
            return Response({'detail': 'Доступ только для роли владельца'}, status=status.HTTP_403_FORBIDDEN)

        try:
            listing = Listing.objects.select_related('owner').get(slug=slug, owner=owner_profile)
        except Listing.DoesNotExist:
            return Response({'detail': 'Объявление не найдено'}, status=status.HTTP_404_NOT_FOUND)

        today = timezone.localdate()
        try:
            year = int(request.query_params.get('year', today.year))
            month = int(request.query_params.get('month', today.month))
        except (TypeError, ValueError):
            return Response({'detail': 'Некорректные параметры year/month'}, status=status.HTTP_400_BAD_REQUEST)
        if month < 1 or month > 12:
            return Response({'detail': 'Месяц должен быть в диапазоне 1..12'}, status=status.HTTP_400_BAD_REQUEST)

        month_start = date(year, month, 1)
        if month == 12:
            next_month = date(year + 1, 1, 1)
        else:
            next_month = date(year, month + 1, 1)
        days_total = (next_month - month_start).days

        interval_start = timezone.make_aware(datetime.combine(month_start, time.min))
        interval_end = timezone.make_aware(datetime.combine(next_month, time.min))

        deals = list(
            Deal.objects.filter(
                listing=listing,
                owner=owner_profile,
                status__in=[DealStatus.PENDING, DealStatus.CONFIRMED, DealStatus.ACTIVE, DealStatus.COMPLETED],
                start_at__lt=interval_end,
                end_at__gt=interval_start,
            ).select_related('agent__user', 'tenant').order_by('start_at', 'created_at')
        )

        deals_payload = []
        for deal in deals:
            start_local = timezone.localtime(deal.start_at).date()
            end_local = timezone.localtime(deal.end_at).date()
            deals_payload.append({
                'id': deal.id,
                'title': listing.title,
                'agent_label': _agent_label_from_deal(deal),
                'total_amount': deal.total_amount,
                'status': deal.status,
                'payment_method': deal.payment_method,
                'residents_count': int(deal.residents_count or 1),
                'start_date': start_local,
                'end_date': end_local,
                'nights': max(1, (end_local - start_local).days),
            })

        days = []
        for offset in range(days_total):
            current_date = month_start + timedelta(days=offset)
            day_start = timezone.make_aware(datetime.combine(current_date, time.min))
            day_end = day_start + timedelta(days=1)
            active_deals = [deal.id for deal in deals if deal.start_at < day_end and deal.end_at > day_start]
            days.append({
                'date': current_date,
                'deal_ids': active_deals,
            })

        payload = {
            'listing_slug': listing.slug,
            'listing_title': listing.title,
            'year': year,
            'month': month,
            'days': days,
            'deals': deals_payload,
        }
        serializer = OwnerListingCalendarSerializer(payload)
        return Response(serializer.data)


class AgentDealCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = AgentDealCreateSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        deal = serializer.save()
        message = (
            'Бронирование создано, средства зарезервированы'
            if deal.payment_method == PaymentMethod.SECURE_PLATFORM
            else 'Бронирование создано с оплатой вне системы'
        )
        return Response(
            {
                'message': message,
                'deal': DealPublicSerializer(deal).data,
            },
            status=status.HTTP_201_CREATED,
        )


class AgentBalanceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        agent_profile = _agent_profile(request)
        if agent_profile is None:
            return Response({'detail': 'Доступ только для роли агента'}, status=status.HTTP_403_FORBIDDEN)
        account = get_or_create_agent_balance(agent_profile)
        serializer = AgentBalanceSerializer(account)
        return Response(serializer.data)


class AgentDealListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        agent_profile = _agent_profile(request)
        if agent_profile is None:
            return Response({'detail': 'Доступ только для роли агента'}, status=status.HTTP_403_FORBIDDEN)
        queryset = _deal_base_queryset().filter(agent=agent_profile).order_by('-created_at')
        serializer = DealListItemSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


class AgentDealDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, deal_id):
        agent_profile = _agent_profile(request)
        if agent_profile is None:
            return Response({'detail': 'Доступ только для роли агента'}, status=status.HTTP_403_FORBIDDEN)
        try:
            deal = _deal_base_queryset().get(pk=deal_id, agent=agent_profile)
        except Deal.DoesNotExist:
            return Response({'detail': 'Сделка не найдена'}, status=status.HTTP_404_NOT_FOUND)
        serializer = DealDetailSerializer(deal, context={'request': request})
        return Response(serializer.data)


class OwnerDealListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        owner_profile = _owner_profile(request)
        if owner_profile is None:
            return Response({'detail': 'Доступ только для роли владельца'}, status=status.HTTP_403_FORBIDDEN)
        queryset = _deal_base_queryset().filter(owner=owner_profile).order_by('-created_at')
        serializer = DealListItemSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


class OwnerDealDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, deal_id):
        owner_profile = _owner_profile(request)
        if owner_profile is None:
            return Response({'detail': 'Доступ только для роли владельца'}, status=status.HTTP_403_FORBIDDEN)
        try:
            deal = _deal_base_queryset().get(pk=deal_id, owner=owner_profile)
        except Deal.DoesNotExist:
            return Response({'detail': 'Сделка не найдена'}, status=status.HTTP_404_NOT_FOUND)
        serializer = DealDetailSerializer(deal, context={'request': request})
        return Response(serializer.data)


class OwnerConfirmDealView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, deal_id):
        user = request.user
        owner_profile = getattr(user, 'owner_profile', None) if user and user.is_authenticated else None
        if owner_profile is None:
            return Response({'detail': 'Доступ только для роли владельца'}, status=status.HTTP_403_FORBIDDEN)

        try:
            deal = Deal.objects.select_related('owner', 'agent').get(pk=deal_id)
        except Deal.DoesNotExist:
            return Response({'detail': 'Сделка не найдена'}, status=status.HTTP_404_NOT_FOUND)

        if deal.owner_id != owner_profile.id:
            return Response({'detail': 'Нет доступа к этой сделке'}, status=status.HTTP_403_FORBIDDEN)
        if deal.status != DealStatus.PENDING:
            return Response({'detail': 'Подтверждение возможно только для pending-сделки'}, status=status.HTTP_400_BAD_REQUEST)

        if deal.payment_method == PaymentMethod.SECURE_PLATFORM:
            confirm_reserved_funds_for_deal(deal, changed_by=user)
            return Response({'message': 'Сделка подтверждена, средства зачислены владельцу'})

        deal.confirmed_at = timezone.now()
        set_deal_status(
            deal,
            DealStatus.CONFIRMED,
            changed_by=user,
            comment='Подтверждение владельцем (оплата вне системы)',
            additional_update_fields=['confirmed_at'],
        )
        return Response({'message': 'Сделка подтверждена (оплата вне системы)'})


class OwnerRejectDealView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, deal_id):
        user = request.user
        owner_profile = getattr(user, 'owner_profile', None) if user and user.is_authenticated else None
        if owner_profile is None:
            return Response({'detail': 'Доступ только для роли владельца'}, status=status.HTTP_403_FORBIDDEN)

        try:
            deal = Deal.objects.select_related('owner', 'agent').get(pk=deal_id)
        except Deal.DoesNotExist:
            return Response({'detail': 'Сделка не найдена'}, status=status.HTTP_404_NOT_FOUND)

        if deal.owner_id != owner_profile.id:
            return Response({'detail': 'Нет доступа к этой сделке'}, status=status.HTTP_403_FORBIDDEN)
        if deal.status != DealStatus.PENDING:
            return Response({'detail': 'Отклонение возможно только для pending-сделки'}, status=status.HTTP_400_BAD_REQUEST)

        comment = str(request.data.get('comment', '')).strip()
        if deal.payment_method == PaymentMethod.SECURE_PLATFORM:
            cancel_reserved_funds_for_deal(deal)
            set_deal_status(
                deal,
                DealStatus.CANCELLED,
                changed_by=user,
                comment=comment or 'Отклонение владельцем (безопасная сделка)',
            )
            return Response({'message': 'Бронь отклонена, средства возвращены агенту'})

        set_deal_status(
            deal,
            DealStatus.CANCELLED,
            changed_by=user,
            comment=comment or 'Отклонение владельцем (оплата вне системы)',
        )
        return Response({'message': 'Бронь отклонена'})
