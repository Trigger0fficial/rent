from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField('Email', unique=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    middle_name = models.CharField('Отчество', max_length=150, blank=True)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email


class OwnerEntityType(models.TextChoices):
    LEGAL_ENTITY = 'legal_entity', 'Юридическое лицо'
    IP = 'individual_entrepreneur', 'ИП'


class OwnerProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='owner_profile',
        verbose_name='Пользователь',
    )
    company_name = models.CharField('Название компании', max_length=255, blank=True)
    entity_type = models.CharField(
        'Тип организации',
        max_length=32,
        choices=OwnerEntityType.choices,
        blank=True,
    )
    inn = models.CharField('ИНН', max_length=12, blank=True)
    ogrn = models.CharField('ОГРН / ОГРНИП', max_length=15, blank=True)
    legal_address = models.TextField('Юридический адрес', blank=True)
    bank_account = models.CharField('Расчётный счёт', max_length=20, blank=True)
    bank_name = models.CharField('Банк', max_length=255, blank=True)
    correspondent_account = models.CharField('Корреспондентский счёт', max_length=20, blank=True)
    bik = models.CharField('БИК', max_length=9, blank=True)
    logo = models.ImageField('Логотип', upload_to='owners/logos/', blank=True)
    brand_primary_color = models.CharField('Основной цвет бренда', max_length=7, blank=True)
    brand_secondary_color = models.CharField('Дополнительный цвет бренда', max_length=7, blank=True)
    custom_domain = models.CharField('Кастомный домен', max_length=255, blank=True)
    hide_platform_brand = models.BooleanField('Скрыть бренд платформы', default=False)
    is_verified = models.BooleanField('Верифицирован', default=False)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Профиль владельца'
        verbose_name_plural = 'Профили владельцев'

    def __str__(self):
        return self.company_name or self.user.email


class AgentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='agent_profile',
        verbose_name='Пользователь',
    )
    region = models.CharField('Регион работы', max_length=255, blank=True)
    specialization = models.CharField('Специализация', max_length=255, blank=True)
    bio = models.TextField('О себе', blank=True)
    rating = models.DecimalField('Рейтинг', max_digits=3, decimal_places=2, default=0)
    is_verified = models.BooleanField('Верифицирован', default=False)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Профиль агента'
        verbose_name_plural = 'Профили агентов'

    def __str__(self):
        return self.user.email


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='employee_profile',
        verbose_name='Пользователь',
    )
    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='employees',
        verbose_name='Владелец',
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_employees',
        verbose_name='Создан пользователем',
    )
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Профиль сотрудника'
        verbose_name_plural = 'Профили сотрудников'

    def __str__(self):
        return f'{self.user.email} ({self.owner})'


class AdminStaffRole(models.TextChoices):
    ADMIN = 'admin', 'Администратор'
    MODERATOR = 'moderator', 'Модератор'
    SUPPORT = 'support', 'Техподдержка'


class AdminStaff(models.Model):
    """Сотрудник административной панели платформы."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='admin_staff',
        verbose_name='Пользователь',
    )
    role = models.CharField(
        'Роль',
        max_length=20,
        choices=AdminStaffRole.choices,
    )
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Сотрудник админ-панели'
        verbose_name_plural = 'Сотрудники админ-панели'

    def __str__(self):
        return f'{self.user.email} ({self.get_role_display()})'
