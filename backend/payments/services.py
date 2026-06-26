from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from deals.models import Deal, DealStatus
from deals.services import set_deal_status

from .models import (
    BalanceAccount,
    BalanceTransaction,
    BalanceTransactionType,
    PaymentStatus,
    SecureDealPayment,
    SecureDealPaymentType,
)


def _to_decimal(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def get_or_create_agent_balance(agent):
    account, _ = BalanceAccount.objects.get_or_create(agent=agent, defaults={'currency': 'RUB'})
    return BalanceAccount.objects.select_for_update().get(pk=account.pk)


def get_or_create_owner_balance(owner):
    account, _ = BalanceAccount.objects.get_or_create(owner=owner, defaults={'currency': 'RUB'})
    return BalanceAccount.objects.select_for_update().get(pk=account.pk)


def apply_financial_operation(
    *,
    account: BalanceAccount,
    deal: Deal | None,
    transaction_type: str,
    amount: Decimal,
    delta_available: Decimal = Decimal('0'),
    delta_frozen: Decimal = Decimal('0'),
    comment: str = '',
    meta: dict | None = None,
):
    """
    Единая безопасная операция: изменяет баланс и пишет транзакцию.
    Любые списания/резервы должны идти через эту функцию.
    """

    amount = _to_decimal(amount)
    delta_available = _to_decimal(delta_available)
    delta_frozen = _to_decimal(delta_frozen)

    next_available = _to_decimal(account.available_amount) + delta_available
    next_frozen = _to_decimal(account.frozen_amount) + delta_frozen

    if next_available < 0:
        raise serializers.ValidationError('Недостаточно средств на балансе')
    if next_frozen < 0:
        raise serializers.ValidationError('Недостаточно средств на замороженном балансе')

    account.available_amount = next_available
    account.frozen_amount = next_frozen
    account.save(update_fields=['available_amount', 'frozen_amount', 'updated_at'])

    BalanceTransaction.objects.create(
        account=account,
        deal=deal,
        transaction_type=transaction_type,
        amount=amount,
        comment=comment,
        meta=meta or {},
    )

    return account


@transaction.atomic
def reserve_secure_funds_for_deal(deal: Deal):
    amount = _to_decimal(deal.total_amount)
    if amount <= 0:
        raise serializers.ValidationError('Сумма сделки должна быть больше нуля')
    if not deal.agent_id:
        raise serializers.ValidationError('Для безопасной сделки должен быть указан агент')

    agent_account = get_or_create_agent_balance(deal.agent)
    owner_account = get_or_create_owner_balance(deal.owner)

    if agent_account.available_amount < amount:
        raise serializers.ValidationError('Недостаточно средств на балансе агента')

    apply_financial_operation(
        account=agent_account,
        deal=deal,
        transaction_type=BalanceTransactionType.RESERVE_OUT,
        amount=amount,
        delta_available=-amount,
        delta_frozen=amount,
        comment='Резервирование средств по сделке',
        meta={'stage': 'booking_created', 'role': 'agent'},
    )
    apply_financial_operation(
        account=owner_account,
        deal=deal,
        transaction_type=BalanceTransactionType.RESERVE_IN,
        amount=amount,
        delta_frozen=amount,
        comment='Резерв входящего платежа по сделке',
        meta={'stage': 'booking_created', 'role': 'owner'},
    )

    SecureDealPayment.objects.create(
        deal=deal,
        payment_type=SecureDealPaymentType.FULL,
        amount=amount,
        status=PaymentStatus.PROCESSING,
        provider='internal_balance',
    )

    return agent_account, owner_account


@transaction.atomic
def confirm_reserved_funds_for_deal(deal: Deal, *, changed_by=None):
    amount = _to_decimal(deal.total_amount)
    if amount <= 0:
        raise serializers.ValidationError('Сумма сделки должна быть больше нуля')
    if not deal.agent_id:
        raise serializers.ValidationError('Для безопасной сделки должен быть указан агент')

    agent_account = get_or_create_agent_balance(deal.agent)
    owner_account = get_or_create_owner_balance(deal.owner)

    if agent_account.frozen_amount < amount:
        raise serializers.ValidationError('На замороженном счете агента недостаточно средств')
    if owner_account.frozen_amount < amount:
        raise serializers.ValidationError('На замороженном счете владельца недостаточно средств')

    apply_financial_operation(
        account=agent_account,
        deal=deal,
        transaction_type=BalanceTransactionType.RELEASE_OUT,
        amount=amount,
        delta_frozen=-amount,
        comment='Списание замороженных средств после подтверждения владельцем',
        meta={'stage': 'owner_confirmed', 'role': 'agent'},
    )
    apply_financial_operation(
        account=owner_account,
        deal=deal,
        transaction_type=BalanceTransactionType.RELEASE_IN,
        amount=amount,
        delta_available=amount,
        delta_frozen=-amount,
        comment='Зачисление на баланс после подтверждения сделки',
        meta={'stage': 'owner_confirmed', 'role': 'owner'},
    )

    secure_payment = deal.secure_payments.order_by('-created_at').first()
    if secure_payment:
        secure_payment.status = PaymentStatus.SUCCEEDED
        secure_payment.paid_at = timezone.now()
        secure_payment.save(update_fields=['status', 'paid_at'])

    deal.confirmed_at = timezone.now()
    set_deal_status(
        deal,
        DealStatus.CONFIRMED,
        changed_by=changed_by,
        comment='Подтверждение владельцем (безопасная сделка)',
        additional_update_fields=['confirmed_at'],
    )

    return agent_account, owner_account


@transaction.atomic
def cancel_reserved_funds_for_deal(deal: Deal):
    amount = _to_decimal(deal.total_amount)
    if amount <= 0:
        raise serializers.ValidationError('Сумма сделки должна быть больше нуля')
    if not deal.agent_id:
        raise serializers.ValidationError('Для отмены безопасной сделки должен быть указан агент')

    agent_account = get_or_create_agent_balance(deal.agent)
    owner_account = get_or_create_owner_balance(deal.owner)

    if agent_account.frozen_amount < amount:
        raise serializers.ValidationError('На замороженном счете агента недостаточно средств для отмены')
    if owner_account.frozen_amount < amount:
        raise serializers.ValidationError('На замороженном счете владельца недостаточно средств для отмены')

    apply_financial_operation(
        account=agent_account,
        deal=deal,
        transaction_type=BalanceTransactionType.REFUND,
        amount=amount,
        delta_available=amount,
        delta_frozen=-amount,
        comment='Возврат средств агенту при отклонении брони',
        meta={'stage': 'owner_rejected', 'role': 'agent'},
    )
    apply_financial_operation(
        account=owner_account,
        deal=deal,
        transaction_type=BalanceTransactionType.RELEASE_OUT,
        amount=amount,
        delta_frozen=-amount,
        comment='Снятие резерва владельца при отклонении брони',
        meta={'stage': 'owner_rejected', 'role': 'owner'},
    )

    secure_payment = deal.secure_payments.order_by('-created_at').first()
    if secure_payment:
        secure_payment.status = PaymentStatus.CANCELLED
        secure_payment.save(update_fields=['status'])

    return agent_account, owner_account
