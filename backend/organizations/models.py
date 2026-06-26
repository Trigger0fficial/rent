from django.db import models

from accounts.models import EmployeeProfile, OwnerProfile


class Branch(models.Model):
    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='branches',
        verbose_name='Владелец',
    )
    name = models.CharField('Название', max_length=255)
    city = models.CharField('Город', max_length=128)
    address = models.CharField('Адрес', max_length=512, blank=True)
    timezone = models.CharField('Часовой пояс', max_length=64, default='Europe/Moscow')
    latitude = models.DecimalField('Широта', max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField('Долгота', max_digits=9, decimal_places=6, null=True, blank=True)
    work_schedule = models.JSONField(
        'График работы',
        default=dict,
        blank=True,
        help_text='{"mon": {"open": "09:00", "close": "21:00"}, ...}',
    )
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Филиал'
        verbose_name_plural = 'Филиалы'

    def __str__(self):
        return f'{self.name} ({self.city})'


class EmployeeBranchAssignment(models.Model):
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='branch_assignments',
        verbose_name='Сотрудник',
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name='employee_assignments',
        verbose_name='Филиал',
    )
    assigned_at = models.DateTimeField('Назначен', auto_now_add=True)

    class Meta:
        verbose_name = 'Привязка сотрудника к филиалу'
        verbose_name_plural = 'Привязки сотрудников к филиалам'
        unique_together = [('employee', 'branch')]

    def __str__(self):
        return f'{self.employee} → {self.branch}'
