from django.conf import settings
from django.db import models

from accounts.models import AgentProfile, EmployeeProfile, OwnerProfile
from listings.models import Listing, ListingUnit


class Tenant(models.Model):
    """Клиент / арендатор (не обязательно пользователь платформы)."""

    full_name = models.CharField('ФИО', max_length=255)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email', blank=True)
    passport_data = models.JSONField('Паспортные данные', default=dict, blank=True)
    notes = models.TextField('Заметки', blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Арендатор'
        verbose_name_plural = 'Арендаторы'

    def __str__(self):
        return self.full_name


class DealStatus(models.TextChoices):
    DRAFT = 'draft', 'Черновик'
    PENDING = 'pending', 'Ожидает подтверждения'
    CONFIRMED = 'confirmed', 'Подтверждена'
    ACTIVE = 'active', 'Активна (заселён)'
    COMPLETED = 'completed', 'Завершена'
    CANCELLED = 'cancelled', 'Отменена'


class PaymentMethod(models.TextChoices):
    SECURE_PLATFORM = 'secure_platform', 'Безопасная сделка'
    EXTERNAL = 'external', 'Оплата вне платформы'


class DealSource(models.TextChoices):
    AGENT = 'agent', 'Агент'
    OWNER_DIRECT = 'owner_direct', 'Напрямую владельцем'
    EMPLOYEE = 'employee', 'Сотрудник'
    WIDGET = 'widget', 'Виджет'
    PUBLIC_PAGE = 'public_page', 'Публичная страница'


class Deal(models.Model):
    listing = models.ForeignKey(
        Listing,
        on_delete=models.PROTECT,
        related_name='deals',
        verbose_name='Объявление',
    )
    unit = models.ForeignKey(
        ListingUnit,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='deals',
        verbose_name='Единица',
    )
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.PROTECT,
        related_name='deals',
        verbose_name='Арендатор',
    )
    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.PROTECT,
        related_name='deals',
        verbose_name='Владелец',
    )
    agent = models.ForeignKey(
        AgentProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deals',
        verbose_name='Агент',
    )
    created_by_employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_deals',
        verbose_name='Оформил сотрудник',
    )
    start_at = models.DateTimeField('Начало аренды')
    end_at = models.DateTimeField('Конец аренды')
    residents_count = models.PositiveIntegerField('Количество жильцов', default=1)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=DealStatus.choices,
        default=DealStatus.DRAFT,
    )
    payment_method = models.CharField(
        'Способ оплаты',
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.EXTERNAL,
    )
    source = models.CharField(
        'Источник',
        max_length=20,
        choices=DealSource.choices,
        default=DealSource.AGENT,
    )
    total_amount = models.DecimalField('Сумма сделки', max_digits=12, decimal_places=2, default=0)
    prepayment_amount = models.DecimalField('Предоплата', max_digits=12, decimal_places=2, default=0)
    currency = models.CharField('Валюта', max_length=3, default='RUB')
    check_in_at = models.DateTimeField('Факт заселения', null=True, blank=True)
    check_out_at = models.DateTimeField('Факт выселения', null=True, blank=True)
    confirmed_at = models.DateTimeField('Подтверждена владельцем', null=True, blank=True)
    on_site_payment_confirmed = models.BooleanField('Оплата на месте подтверждена', default=False)
    booking_note = models.TextField('Примечание к бронированию', blank=True)
    guests_data = models.JSONField('Данные гостей', default=list, blank=True)
    notes = models.TextField('Комментарии', blank=True)
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Сделка'
        verbose_name_plural = 'Сделки'
        indexes = [
            models.Index(fields=['status', 'start_at']),
            models.Index(fields=['owner', 'created_at']),
            models.Index(fields=['agent', 'created_at']),
        ]

    def __str__(self):
        return f'Сделка #{self.pk} — {self.listing.title}'

    @property
    def uses_secure_deal(self):
        return self.payment_method == PaymentMethod.SECURE_PLATFORM


class DealStatusHistory(models.Model):
    deal = models.ForeignKey(
        Deal,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name='Сделка',
    )
    from_status = models.CharField('Было', max_length=16, choices=DealStatus.choices, blank=True)
    to_status = models.CharField('Стало', max_length=16, choices=DealStatus.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Изменил',
    )
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'История статуса сделки'
        verbose_name_plural = 'История статусов сделок'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.deal_id}: {self.from_status} → {self.to_status}'


class CheckInReport(models.Model):
    deal = models.ForeignKey(
        Deal,
        on_delete=models.CASCADE,
        related_name='check_in_reports',
        verbose_name='Сделка',
    )
    report_type = models.CharField(
        'Тип',
        max_length=16,
        choices=[('check_in', 'Заселение'), ('check_out', 'Выселение')],
    )
    photos = models.JSONField('Фотографии', default=list, blank=True)
    condition_notes = models.TextField('Состояние', blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Создал',
    )
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Акт приёма-передачи'
        verbose_name_plural = 'Акты приёма-передачи'

    def __str__(self):
        return f'{self.deal} — {self.report_type}'
