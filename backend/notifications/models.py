from django.conf import settings
from django.db import models


class NotificationChannel(models.TextChoices):
    IN_APP = 'in_app', 'Внутри платформы'
    SMS = 'sms', 'SMS'
    EMAIL = 'email', 'Email'
    MESSENGER = 'messenger', 'Мессенджер'


class NotificationEvent(models.TextChoices):
    PARTNERSHIP_REQUEST = 'partnership_request', 'Запрос партнёрства'
    PARTNERSHIP_DECISION = 'partnership_decision', 'Решение по партнёрству'
    DEAL_CREATED = 'deal_created', 'Новая сделка'
    DEAL_STATUS_CHANGED = 'deal_status_changed', 'Статус сделки изменён'
    PAYOUT_STATUS_CHANGED = 'payout_status_changed', 'Статус выплаты изменён'
    SHOWCASE_MODERATION = 'showcase_moderation', 'Модерация витрины'
    SUBSCRIPTION_EXPIRING = 'subscription_expiring', 'Подписка истекает'
    SUPPORT_REPLY = 'support_reply', 'Ответ поддержки'


class NotificationTemplate(models.Model):
    code = models.CharField('Код', max_length=64, unique=True)
    event = models.CharField('Событие', max_length=32, choices=NotificationEvent.choices)
    channel = models.CharField('Канал', max_length=16, choices=NotificationChannel.choices)
    subject = models.CharField('Тема', max_length=255, blank=True)
    body_template = models.TextField('Шаблон текста')
    is_active = models.BooleanField('Активен', default=True)

    class Meta:
        verbose_name = 'Шаблон уведомления'
        verbose_name_plural = 'Шаблоны уведомлений'
        unique_together = [('event', 'channel')]

    def __str__(self):
        return f'{self.code} ({self.get_channel_display()})'


class NotificationStatus(models.TextChoices):
    PENDING = 'pending', 'Ожидает отправки'
    SENT = 'sent', 'Отправлено'
    FAILED = 'failed', 'Ошибка'
    READ = 'read', 'Прочитано'


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Получатель',
    )
    event = models.CharField('Событие', max_length=32, choices=NotificationEvent.choices)
    channel = models.CharField('Канал', max_length=16, choices=NotificationChannel.choices)
    title = models.CharField('Заголовок', max_length=255)
    body = models.TextField('Текст')
    payload = models.JSONField('Данные', default=dict, blank=True)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
    )
    sent_at = models.DateTimeField('Отправлено', null=True, blank=True)
    read_at = models.DateTimeField('Прочитано', null=True, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient} — {self.title}'


class NotificationPreference(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preferences',
        verbose_name='Пользователь',
    )
    event = models.CharField('Событие', max_length=32, choices=NotificationEvent.choices)
    channel = models.CharField('Канал', max_length=16, choices=NotificationChannel.choices)
    is_enabled = models.BooleanField('Включено', default=True)

    class Meta:
        verbose_name = 'Настройка уведомлений'
        verbose_name_plural = 'Настройки уведомлений'
        unique_together = [('user', 'event', 'channel')]

    def __str__(self):
        return f'{self.user} — {self.event}/{self.channel}'
