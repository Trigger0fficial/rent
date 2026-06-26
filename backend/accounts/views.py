from decimal import Decimal

from django.db.models import Count, Sum
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from deals.models import Deal, DealStatus
from listings.models import Listing
from organizations.models import Branch
from payments.models import BalanceAccount, BalanceTransaction, BalanceTransactionType
from subscriptions.models import Subscription, UsageMetric

from .serializers import (
    AgentProfileSerializer,
    ChangePasswordSerializer,
    ChangePhoneSerializer,
    LoginSerializer,
    OwnerAccountOverviewSerializer,
    OwnerProfileSerializer,
    RegisterSerializer,
    build_auth_tokens,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'message': 'Регистрация успешна'},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = build_auth_tokens(serializer.validated_data['user'])
        return Response(
            {
                'message': 'Авторизация успешна',
                **tokens,
            }
        )


class OwnerMeView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_owner_profile(self, request):
        if not hasattr(request.user, 'owner_profile'):
            raise PermissionDenied('Доступ только для роли владельца')
        return request.user.owner_profile

    def get(self, request):
        owner_profile = self._get_owner_profile(request)
        serializer = OwnerProfileSerializer(owner_profile)
        return Response(serializer.data)

    def put(self, request):
        owner_profile = self._get_owner_profile(request)
        serializer = OwnerProfileSerializer(owner_profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {
                'message': 'Данные профиля обновлены',
                'profile': serializer.data,
            }
        )


_OWNER_TRANSACTION_META = {
    BalanceTransactionType.DEPOSIT: ('incoming', 'available', Decimal('1')),
    BalanceTransactionType.RESERVE_IN: ('hold', 'frozen', Decimal('1')),
    BalanceTransactionType.RELEASE_IN: ('incoming', 'available', Decimal('1')),
    BalanceTransactionType.RESERVE_OUT: ('outgoing', 'available', Decimal('-1')),
    BalanceTransactionType.RELEASE_OUT: ('outgoing', 'frozen', Decimal('-1')),
    BalanceTransactionType.REFUND: ('outgoing', 'available', Decimal('-1')),
}

_USAGE_LABELS = {
    UsageMetric.BRANCHES: 'Филиалы',
    UsageMetric.LISTINGS: 'Объекты',
    UsageMetric.AGENTS: 'Агенты',
    UsageMetric.EMPLOYEES: 'Сотрудники',
    UsageMetric.API_CALLS: 'API-запросы',
    UsageMetric.PARTNERSHIPS: 'Партнёрства',
}


class OwnerAccountOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_owner_profile(self, request):
        if not hasattr(request.user, 'owner_profile'):
            raise PermissionDenied('Доступ только для роли владельца')
        return request.user.owner_profile

    def _fallback_limits(self, owner_profile):
        listings_count = Listing.objects.filter(owner=owner_profile).count()
        branches_count = Branch.objects.filter(owner=owner_profile).count()
        return [
            {
                'metric': UsageMetric.LISTINGS,
                'label': _USAGE_LABELS[UsageMetric.LISTINGS],
                'current': listings_count,
                'limit': 50,
                'remaining': max(0, 50 - listings_count),
                'progress_percent': min(100, int((listings_count / 50) * 100)) if 50 else 0,
            },
            {
                'metric': UsageMetric.BRANCHES,
                'label': _USAGE_LABELS[UsageMetric.BRANCHES],
                'current': branches_count,
                'limit': 20,
                'remaining': max(0, 20 - branches_count),
                'progress_percent': min(100, int((branches_count / 20) * 100)) if 20 else 0,
            },
        ]

    def get(self, request):
        owner_profile = self._get_owner_profile(request)
        account, _ = BalanceAccount.objects.get_or_create(owner=owner_profile, defaults={'currency': 'RUB'})

        transactions_qs = (
            BalanceTransaction.objects
            .filter(account=account)
            .select_related('deal')
            .order_by('-created_at')[:300]
        )

        incoming_amount = Decimal('0')
        outgoing_amount = Decimal('0')
        hold_amount = Decimal('0')
        transactions = []
        for item in transactions_qs:
            direction, scope, sign = _OWNER_TRANSACTION_META.get(
                item.transaction_type,
                ('hold', 'frozen', Decimal('1')),
            )
            signed_amount = item.amount * sign
            if direction == 'incoming':
                incoming_amount += item.amount
            elif direction == 'outgoing':
                outgoing_amount += item.amount
            else:
                hold_amount += item.amount

            transactions.append({
                'id': item.id,
                'transaction_type': item.transaction_type,
                'transaction_type_label': item.get_transaction_type_display(),
                'direction': direction,
                'scope': scope,
                'amount': item.amount,
                'signed_amount': signed_amount,
                'comment': item.comment or '',
                'deal_id': item.deal_id,
                'created_at': item.created_at,
                'currency': account.currency,
            })

        subscription = (
            Subscription.objects
            .select_related('plan')
            .prefetch_related('usage_counters')
            .filter(user=request.user)
            .order_by('-current_period_end')
            .first()
        )

        now = timezone.now()
        subscription_payload = None
        limits_payload = []
        if subscription:
            days_left = max(0, (subscription.current_period_end.date() - now.date()).days)
            subscription_payload = {
                'plan_name': subscription.plan.name,
                'status': subscription.status,
                'billing_period': subscription.billing_period,
                'current_period_start': subscription.current_period_start,
                'current_period_end': subscription.current_period_end,
                'days_left': days_left,
                'price_monthly': subscription.plan.price_monthly,
                'price_yearly': subscription.plan.price_yearly,
            }

            for usage in subscription.usage_counters.all().order_by('metric'):
                limit_value = usage.limit_value if usage.limit_value and usage.limit_value > 0 else None
                remaining = max(0, limit_value - usage.current_count) if limit_value is not None else None
                progress_percent = (
                    min(100, int((usage.current_count / limit_value) * 100))
                    if limit_value
                    else 0
                )
                limits_payload.append({
                    'metric': usage.metric,
                    'label': _USAGE_LABELS.get(usage.metric, usage.get_metric_display()),
                    'current': usage.current_count,
                    'limit': limit_value,
                    'remaining': remaining,
                    'progress_percent': progress_percent,
                })

        if not limits_payload:
            limits_payload = self._fallback_limits(owner_profile)

        owner_listings = list(
            Listing.objects.filter(owner=owner_profile)
            .values('id', 'slug', 'title')
            .order_by('-created_at')
        )
        deal_stats = (
            Deal.objects
            .filter(
                owner=owner_profile,
                status__in=[DealStatus.PENDING, DealStatus.CONFIRMED, DealStatus.ACTIVE, DealStatus.COMPLETED],
            )
            .values('listing_id')
            .annotate(
                orders_count=Count('id'),
                revenue_amount=Sum('total_amount'),
            )
        )
        stats_map = {
            row['listing_id']: {
                'orders_count': int(row.get('orders_count') or 0),
                'revenue_amount': row.get('revenue_amount') or Decimal('0'),
            }
            for row in deal_stats
        }
        listing_metrics = []
        for item in owner_listings:
            stat = stats_map.get(item['id'], {'orders_count': 0, 'revenue_amount': Decimal('0')})
            listing_metrics.append({
                'listing_id': item['id'],
                'listing_slug': item['slug'] or '',
                'listing_title': item['title'] or 'Объект',
                'orders_count': stat['orders_count'],
                'revenue_amount': stat['revenue_amount'],
            })

        payload = {
            'owner': {
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'middle_name': request.user.middle_name or '',
                'company_name': owner_profile.company_name,
                'entity_type': owner_profile.entity_type,
            },
            'balance': {
                'available_amount': account.available_amount,
                'frozen_amount': account.frozen_amount,
                'currency': account.currency,
            },
            'subscription': subscription_payload,
            'limits': limits_payload,
            'transactions': transactions,
            'listing_metrics': listing_metrics[:16],
            'transaction_totals': {
                'incoming_amount': incoming_amount,
                'outgoing_amount': outgoing_amount,
                'hold_amount': hold_amount,
                'total_count': len(transactions),
            },
        }
        serializer = OwnerAccountOverviewSerializer(payload)
        return Response(serializer.data)


class OwnerChangePhoneView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'owner_profile'):
            raise PermissionDenied('Доступ только для роли владельца')

        serializer = ChangePhoneSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.update_user(request.user)
        return Response({'message': 'Номер телефона обновлён'})


class OwnerChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'owner_profile'):
            raise PermissionDenied('Доступ только для роли владельца')

        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.update_user(request.user)
        return Response({'message': 'Пароль успешно обновлён'})


class AgentMeView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_agent_profile(self, request):
        if not hasattr(request.user, 'agent_profile'):
            raise PermissionDenied('Доступ только для роли агента')
        return request.user.agent_profile

    def get(self, request):
        agent_profile = self._get_agent_profile(request)
        serializer = AgentProfileSerializer(agent_profile)
        return Response(serializer.data)

    def put(self, request):
        agent_profile = self._get_agent_profile(request)
        serializer = AgentProfileSerializer(agent_profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {
                'message': 'Данные профиля обновлены',
                'profile': serializer.data,
            }
        )


class AgentChangePhoneView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'agent_profile'):
            raise PermissionDenied('Доступ только для роли агента')

        serializer = ChangePhoneSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.update_user(request.user)
        return Response({'message': 'Номер телефона обновлён'})


class AgentChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'agent_profile'):
            raise PermissionDenied('Доступ только для роли агента')

        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.update_user(request.user)
        return Response({'message': 'Пароль успешно обновлён'})
