from django.db import models

from accounts.models import AdminStaff, OwnerProfile


class OwnerShowcase(models.Model):
    """Публичная витрина владельца (white label)."""

    owner = models.OneToOneField(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='showcase',
        verbose_name='Владелец',
    )
    slug = models.SlugField('Slug', max_length=128, unique=True)
    seo_title = models.CharField('SEO заголовок', max_length=255, blank=True)
    seo_description = models.TextField('SEO описание', blank=True)
    is_published = models.BooleanField('Опубликована', default=False)
    settings = models.JSONField('Настройки', default=dict, blank=True)
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Витрина владельца'
        verbose_name_plural = 'Витрины владельцев'

    def __str__(self):
        return f'Витрина {self.owner} ({self.slug})'


class ShowcaseWidgetType(models.TextChoices):
    CALENDAR = 'calendar', 'Календарь'
    BOOKING_FORM = 'booking_form', 'Форма бронирования'


class ShowcaseWidget(models.Model):
    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='widgets',
        verbose_name='Владелец',
    )
    widget_type = models.CharField('Тип', max_length=20, choices=ShowcaseWidgetType.choices)
    embed_token = models.CharField('Токен встраивания', max_length=64, unique=True)
    allowed_domains = models.JSONField('Разрешённые домены', default=list, blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Виджет'
        verbose_name_plural = 'Виджеты'

    def __str__(self):
        return f'{self.owner} — {self.get_widget_type_display()}'


class ShowcaseApplicationStatus(models.TextChoices):
    PENDING = 'pending', 'На модерации'
    APPROVED = 'approved', 'Одобрено'
    REJECTED = 'rejected', 'Отклонено'
    REVOKED = 'revoked', 'Отозвано'


class ShowcaseApplication(models.Model):
    """
    Заявка владельца на размещение в общей витрине платформы.
    Модерируется админом / модератором.
    """

    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='showcase_applications',
        verbose_name='Владелец',
    )
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)
    category_codes = models.JSONField('Категории', default=list, blank=True)
    region = models.CharField('Регион', max_length=255, blank=True)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=ShowcaseApplicationStatus.choices,
        default=ShowcaseApplicationStatus.PENDING,
    )
    moderated_by = models.ForeignKey(
        AdminStaff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_applications',
        verbose_name='Модератор',
    )
    moderated_at = models.DateTimeField('Дата модерации', null=True, blank=True)
    rejection_reason = models.TextField('Причина отклонения', blank=True)
    showcase_data = models.JSONField('Данные витрины', default=dict, blank=True)
    created_at = models.DateTimeField('Подана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Заявка на витрину'
        verbose_name_plural = 'Заявки на витрину'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.owner} — {self.title} ({self.get_status_display()})'
