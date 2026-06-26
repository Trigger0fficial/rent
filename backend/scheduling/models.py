from django.conf import settings
from django.db import models

from listings.models import Listing, ListingUnit
from organizations.models import Branch


class ScheduleException(models.Model):
    """Исключения в графике: праздники, выходные, сезонные периоды."""

    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='schedule_exceptions',
        verbose_name='Филиал',
    )
    unit = models.ForeignKey(
        ListingUnit,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='schedule_exceptions',
        verbose_name='Единица',
    )
    date = models.DateField('Дата')
    is_closed = models.BooleanField('Закрыто', default=True)
    custom_hours = models.JSONField('Особый график', default=dict, blank=True)
    title = models.CharField('Название', max_length=255, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Исключение в расписании'
        verbose_name_plural = 'Исключения в расписании'

    def __str__(self):
        target = self.unit or self.branch
        return f'{target} — {self.date}'


class SlotConfig(models.Model):
    """Настройки слотов бронирования для объявления."""

    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='slot_configs',
        verbose_name='Объявление',
    )
    day_of_week = models.PositiveSmallIntegerField(
        'День недели',
        help_text='0=понедельник, 6=воскресенье',
    )
    booking_step_minutes = models.PositiveIntegerField('Шаг (мин)', default=1440)
    allowed_durations = models.JSONField('Длительности (мин)', default=list, blank=True)
    max_bookings_per_date = models.PositiveIntegerField('Макс. броней на дату', null=True, blank=True)

    class Meta:
        verbose_name = 'Конфигурация слотов'
        verbose_name_plural = 'Конфигурации слотов'
        unique_together = [('listing', 'day_of_week')]

    def __str__(self):
        return f'{self.listing} — день {self.day_of_week}'


class SlotBlock(models.Model):
    """Ручная блокировка слотов."""

    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='slot_blocks',
        verbose_name='Филиал',
    )
    unit = models.ForeignKey(
        ListingUnit,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='slot_blocks',
        verbose_name='Единица',
    )
    starts_at = models.DateTimeField('Начало')
    ends_at = models.DateTimeField('Конец')
    reason = models.CharField('Причина', max_length=255, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_slot_blocks',
        verbose_name='Создал',
    )
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Блокировка слота'
        verbose_name_plural = 'Блокировки слотов'

    def __str__(self):
        return f'Блок {self.starts_at} — {self.ends_at}'
