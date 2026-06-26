from django.conf import settings
from django.db import models

from accounts.models import AdminStaff


class TicketStatus(models.TextChoices):
    OPEN = 'open', 'Открыт'
    IN_PROGRESS = 'in_progress', 'В работе'
    WAITING_USER = 'waiting_user', 'Ожидает ответа пользователя'
    RESOLVED = 'resolved', 'Решён'
    CLOSED = 'closed', 'Закрыт'


class TicketCategory(models.TextChoices):
    BILLING = 'billing', 'Оплата и подписки'
    DEALS = 'deals', 'Сделки'
    TECHNICAL = 'technical', 'Техническая проблема'
    SHOWCASE = 'showcase', 'Витрина'
    OTHER = 'other', 'Другое'


class SupportTicket(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_tickets',
        verbose_name='Пользователь',
    )
    subject = models.CharField('Тема', max_length=255)
    category = models.CharField(
        'Категория',
        max_length=20,
        choices=TicketCategory.choices,
        default=TicketCategory.OTHER,
    )
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.OPEN,
    )
    assigned_to = models.ForeignKey(
        AdminStaff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets',
        verbose_name='Назначен',
        help_text='Сотрудник ТП или модератор',
    )
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)
    closed_at = models.DateTimeField('Закрыт', null=True, blank=True)

    class Meta:
        verbose_name = 'Тикет поддержки'
        verbose_name_plural = 'Тикеты поддержки'
        ordering = ['-updated_at']

    def __str__(self):
        return f'#{self.pk} {self.subject}'


class SupportMessage(models.Model):
    ticket = models.ForeignKey(
        SupportTicket,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='Тикет',
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='support_messages',
        verbose_name='Отправитель',
    )
    body = models.TextField('Сообщение')
    is_staff_reply = models.BooleanField('Ответ сотрудника', default=False)
    attachments = models.JSONField('Вложения', default=list, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Сообщение поддержки'
        verbose_name_plural = 'Сообщения поддержки'
        ordering = ['created_at']

    def __str__(self):
        return f'Тикет #{self.ticket_id} — {self.created_at}'
