from django.conf import settings
from django.db import models


class PlanType(models.TextChoices):
    OWNER = 'owner', 'Владелец'
    AGENT = 'agent', 'Агент'


class FeatureValueType(models.TextChoices):
    BOOLEAN = 'boolean', 'Да/Нет'
    INTEGER = 'integer', 'Число'
    JSON = 'json', 'JSON'


class Feature(models.Model):
    """Справочник функций платформы для включения в тарифы."""

    code = models.CharField('Код', max_length=64, unique=True)
    name = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)
    value_type = models.CharField(
        'Тип значения',
        max_length=16,
        choices=FeatureValueType.choices,
        default=FeatureValueType.BOOLEAN,
    )
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Функция'
        verbose_name_plural = 'Функции'

    def __str__(self):
        return self.name


class SubscriptionPlan(models.Model):
    plan_type = models.CharField('Тип плана', max_length=16, choices=PlanType.choices)
    code = models.CharField('Код', max_length=32)
    name = models.CharField('Название', max_length=128)
    description = models.TextField('Описание', blank=True)
    price_monthly = models.DecimalField('Цена/мес', max_digits=10, decimal_places=2, default=0)
    price_yearly = models.DecimalField('Цена/год', max_digits=10, decimal_places=2, default=0)
    secure_deal_commission_percent = models.DecimalField(
        'Комиссия с безопасной сделки (%)',
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text='Только для тарифов агентов. Комиссия платформы снимается только с агента.',
    )
    is_active = models.BooleanField('Активен', default=True)
    sort_order = models.PositiveIntegerField('Порядок', default=0)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Тарифный план'
        verbose_name_plural = 'Тарифные планы'
        unique_together = [('plan_type', 'code')]
        ordering = ['plan_type', 'sort_order']

    def __str__(self):
        return f'{self.name} ({self.get_plan_type_display()})'


class PlanFeature(models.Model):
    """Привязка функции к тарифу с возможностью включить/выключить и задать лимит."""

    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.CASCADE,
        related_name='plan_features',
        verbose_name='Тариф',
    )
    feature = models.ForeignKey(
        Feature,
        on_delete=models.CASCADE,
        related_name='plan_features',
        verbose_name='Функция',
    )
    is_enabled = models.BooleanField('Включена', default=True)
    limit_value = models.PositiveIntegerField('Лимит', null=True, blank=True)
    config = models.JSONField('Доп. настройки', default=dict, blank=True)

    class Meta:
        verbose_name = 'Функция тарифа'
        verbose_name_plural = 'Функции тарифов'
        unique_together = [('plan', 'feature')]

    def __str__(self):
        status = 'вкл' if self.is_enabled else 'выкл'
        return f'{self.plan} — {self.feature} ({status})'


class Addon(models.Model):
    code = models.CharField('Код', max_length=64, unique=True)
    name = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)
    price_monthly = models.DecimalField('Цена/мес', max_digits=10, decimal_places=2, default=0)
    applicable_plan_types = models.CharField(
        'Применим к',
        max_length=32,
        choices=PlanType.choices,
        blank=True,
        help_text='Пусто = для всех типов планов',
    )
    is_active = models.BooleanField('Активен', default=True)

    class Meta:
        verbose_name = 'Платный аддон'
        verbose_name_plural = 'Платные аддоны'

    def __str__(self):
        return self.name


class SubscriptionStatus(models.TextChoices):
    ACTIVE = 'active', 'Активна'
    PAST_DUE = 'past_due', 'Просрочена'
    CANCELLED = 'cancelled', 'Отменена'
    TRIAL = 'trial', 'Пробный период'


class BillingPeriod(models.TextChoices):
    MONTHLY = 'monthly', 'Ежемесячно'
    YEARLY = 'yearly', 'Ежегодно'


class Subscription(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Пользователь',
    )
    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name='subscriptions',
        verbose_name='Тариф',
    )
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.ACTIVE,
    )
    billing_period = models.CharField(
        'Период оплаты',
        max_length=16,
        choices=BillingPeriod.choices,
        default=BillingPeriod.MONTHLY,
    )
    current_period_start = models.DateTimeField('Начало периода')
    current_period_end = models.DateTimeField('Конец периода')
    external_subscription_id = models.CharField(
        'ID подписки у провайдера',
        max_length=255,
        blank=True,
    )
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'

    def __str__(self):
        return f'{self.user} — {self.plan} ({self.get_status_display()})'


class SubscriptionAddon(models.Model):
    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.CASCADE,
        related_name='addons',
        verbose_name='Подписка',
    )
    addon = models.ForeignKey(
        Addon,
        on_delete=models.PROTECT,
        related_name='subscription_addons',
        verbose_name='Аддон',
    )
    quantity = models.PositiveIntegerField('Количество', default=1)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Аддон подписки'
        verbose_name_plural = 'Аддоны подписок'

    def __str__(self):
        return f'{self.subscription} + {self.addon}'


class UsageMetric(models.TextChoices):
    BRANCHES = 'branches', 'Филиалы'
    LISTINGS = 'listings', 'Объявления'
    AGENTS = 'agents', 'Агенты'
    EMPLOYEES = 'employees', 'Сотрудники'
    API_CALLS = 'api_calls', 'API-запросы'
    PARTNERSHIPS = 'partnerships', 'Партнёрства'


class SubscriptionUsage(models.Model):
    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.CASCADE,
        related_name='usage_counters',
        verbose_name='Подписка',
    )
    metric = models.CharField('Метрика', max_length=32, choices=UsageMetric.choices)
    current_count = models.PositiveIntegerField('Текущее значение', default=0)
    limit_value = models.PositiveIntegerField('Лимит', null=True, blank=True)
    period_start = models.DateTimeField('Начало периода')

    class Meta:
        verbose_name = 'Счётчик использования'
        verbose_name_plural = 'Счётчики использования'
        unique_together = [('subscription', 'metric', 'period_start')]

    def __str__(self):
        return f'{self.subscription} — {self.metric}: {self.current_count}/{self.limit_value}'
