from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import AgentProfile, OwnerProfile
from deals.models import Deal
from subscriptions.models import Subscription


class PaymentStatus(models.TextChoices):
    PENDING = 'pending', 'Ожидает'
    PROCESSING = 'processing', 'В обработке'
    SUCCEEDED = 'succeeded', 'Успешно'
    FAILED = 'failed', 'Ошибка'
    REFUNDED = 'refunded', 'Возврат'
    CANCELLED = 'cancelled', 'Отменён'


class SubscriptionPayment(models.Model):
    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Подписка',
    )
    amount = models.DecimalField('Сумма', max_digits=10, decimal_places=2)
    status = models.CharField('Статус', max_length=16, choices=PaymentStatus.choices)
    provider = models.CharField('Провайдер', max_length=64, blank=True)
    provider_payment_id = models.CharField('ID платежа у провайдера', max_length=255, blank=True)
    invoice_url = models.URLField('Ссылка на счёт', blank=True)
    paid_at = models.DateTimeField('Оплачено', null=True, blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Платёж за подписку'
        verbose_name_plural = 'Платежи за подписки'

    def __str__(self):
        return f'Подписка {self.subscription_id} — {self.amount}'


class SecureDealPaymentType(models.TextChoices):
    PREPAYMENT = 'prepayment', 'Предоплата'
    FULL = 'full', 'Полная оплата'
    REFUND = 'refund', 'Возврат'


class SecureDealPayment(models.Model):
    """Оплата в рамках безопасной сделки."""

    deal = models.ForeignKey(
        Deal,
        on_delete=models.CASCADE,
        related_name='secure_payments',
        verbose_name='Сделка',
    )
    payment_type = models.CharField('Тип', max_length=16, choices=SecureDealPaymentType.choices)
    amount = models.DecimalField('Сумма', max_digits=12, decimal_places=2)
    status = models.CharField('Статус', max_length=16, choices=PaymentStatus.choices)
    provider = models.CharField('Провайдер', max_length=64, blank=True)
    provider_payment_id = models.CharField('ID платежа у провайдера', max_length=255, blank=True)
    receipt_url = models.URLField('Чек', blank=True)
    paid_at = models.DateTimeField('Оплачено', null=True, blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Платёж безопасной сделки'
        verbose_name_plural = 'Платежи безопасных сделок'

    def __str__(self):
        return f'Сделка {self.deal_id} — {self.amount} ({self.get_payment_type_display()})'


class AgentCommissionStatus(models.TextChoices):
    PENDING = 'pending', 'Ожидает списания'
    CHARGED = 'charged', 'Списано'
    FAILED = 'failed', 'Ошибка'
    REFUNDED = 'refunded', 'Возвращено'


class AgentPlatformCommission(models.Model):
    """
    Комиссия платформы с безопасной сделки.
    Снимается ТОЛЬКО с агента, ставка зависит от тарифа агента.
    """

    deal = models.OneToOneField(
        Deal,
        on_delete=models.CASCADE,
        related_name='platform_commission',
        verbose_name='Сделка',
    )
    agent = models.ForeignKey(
        AgentProfile,
        on_delete=models.PROTECT,
        related_name='platform_commissions',
        verbose_name='Агент',
    )
    rate_percent = models.DecimalField(
        'Ставка (%)',
        max_digits=5,
        decimal_places=2,
        help_text='Ставка на момент сделки по тарифу агента',
    )
    amount = models.DecimalField('Сумма комиссии', max_digits=12, decimal_places=2)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=AgentCommissionStatus.choices,
        default=AgentCommissionStatus.PENDING,
    )
    charged_at = models.DateTimeField('Списано', null=True, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Комиссия платформы с агента'
        verbose_name_plural = 'Комиссии платформы с агентов'

    def __str__(self):
        return f'Агент {self.agent_id} — {self.amount} ({self.rate_percent}%)'


class AgentPayoutStatus(models.TextChoices):
    PENDING = 'pending', 'Ожидает'
    OWNER_CONFIRMED = 'owner_confirmed', 'Подтверждено владельцем'
    AGENT_CONFIRMED = 'agent_confirmed', 'Подтверждено агентом'
    COMPLETED = 'completed', 'Завершено'
    DISPUTED = 'disputed', 'Спор'


class AgentPayout(models.Model):
    """Выплата агенту от владельца (комиссия агента за сделку, вне платформенной комиссии)."""

    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='agent_payouts',
        verbose_name='Владелец',
    )
    agent = models.ForeignKey(
        AgentProfile,
        on_delete=models.CASCADE,
        related_name='payouts',
        verbose_name='Агент',
    )
    period_start = models.DateField('Начало периода')
    period_end = models.DateField('Конец периода')
    total_amount = models.DecimalField('Сумма', max_digits=12, decimal_places=2)
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=AgentPayoutStatus.choices,
        default=AgentPayoutStatus.PENDING,
    )
    owner_confirmed_at = models.DateTimeField('Подтверждено владельцем', null=True, blank=True)
    agent_confirmed_at = models.DateTimeField('Подтверждено агентом', null=True, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Выплата агенту'
        verbose_name_plural = 'Выплаты агентам'

    def __str__(self):
        return f'{self.owner} → {self.agent}: {self.total_amount}'


class FinancialDocumentType(models.TextChoices):
    RECEIPT = 'receipt', 'Чек'
    INVOICE = 'invoice', 'Счёт'
    ACT = 'act', 'Акт'


class FinancialDocument(models.Model):
    content_type = models.CharField('Тип сущности', max_length=64)
    object_id = models.PositiveIntegerField('ID сущности')
    document_type = models.CharField('Тип документа', max_length=16, choices=FinancialDocumentType.choices)
    file = models.FileField('Файл', upload_to='financial/', blank=True)
    file_url = models.URLField('Ссылка', blank=True)
    exported_to_accounting_at = models.DateTimeField('Выгружено в учёт', null=True, blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Финансовый документ'
        verbose_name_plural = 'Финансовые документы'

    def __str__(self):
        return f'{self.get_document_type_display()} — {self.content_type}:{self.object_id}'


class BalanceAccount(models.Model):
    """Баланс участника сделок (доступный + замороженный)."""

    owner = models.OneToOneField(
        OwnerProfile,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='balance_account',
        verbose_name='Владелец',
    )
    agent = models.OneToOneField(
        AgentProfile,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='balance_account',
        verbose_name='Агент',
    )
    available_amount = models.DecimalField('Доступно', max_digits=14, decimal_places=2, default=0)
    frozen_amount = models.DecimalField('Заморожено', max_digits=14, decimal_places=2, default=0)
    currency = models.CharField('Валюта', max_length=3, default='RUB')
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлен', auto_now=True)

    class Meta:
        verbose_name = 'Баланс'
        verbose_name_plural = 'Балансы'

    def clean(self):
        has_owner = self.owner_id is not None
        has_agent = self.agent_id is not None
        if has_owner == has_agent:
            raise ValidationError('Баланс должен принадлежать либо владельцу, либо агенту')

    def __str__(self):
        if self.owner_id:
            return f'Баланс владельца {self.owner_id}'
        return f'Баланс агента {self.agent_id}'


class BalanceTransactionType(models.TextChoices):
    DEPOSIT = 'deposit', 'Пополнение'
    RESERVE_OUT = 'reserve_out', 'Резервирование у агента'
    RESERVE_IN = 'reserve_in', 'Резервирование у владельца'
    RELEASE_IN = 'release_in', 'Зачисление из резерва'
    RELEASE_OUT = 'release_out', 'Списание из резерва'
    REFUND = 'refund', 'Возврат'


class BalanceTransaction(models.Model):
    account = models.ForeignKey(
        BalanceAccount,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name='Баланс',
    )
    deal = models.ForeignKey(
        Deal,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='balance_transactions',
        verbose_name='Сделка',
    )
    transaction_type = models.CharField('Тип', max_length=24, choices=BalanceTransactionType.choices)
    amount = models.DecimalField('Сумма', max_digits=14, decimal_places=2)
    comment = models.CharField('Комментарий', max_length=255, blank=True)
    meta = models.JSONField('Детали', default=dict, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Транзакция баланса'
        verbose_name_plural = 'Транзакции баланса'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.account_id}: {self.transaction_type} {self.amount}'
