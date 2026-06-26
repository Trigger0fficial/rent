from django.conf import settings
from django.db import models

from accounts.models import OwnerProfile
from organizations.models import Branch


class Category(models.Model):
    code = models.CharField('Код', max_length=32, unique=True)
    name = models.CharField('Название', max_length=128)
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class ListingStatus(models.TextChoices):
    DRAFT = 'draft', 'Черновик'
    PUBLISHED = 'published', 'Опубликовано'
    ARCHIVED = 'archived', 'В архиве'


class Listing(models.Model):
    """
    Базовое объявление (multi-table inheritance).
    Дочерние модели: ApartmentListing, YachtListing.
    """

    owner = models.ForeignKey(
        OwnerProfile,
        on_delete=models.CASCADE,
        related_name='listings',
        verbose_name='Владелец',
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name='listings',
        verbose_name='Филиал',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='listings',
        verbose_name='Категория',
    )
    title = models.CharField('Заголовок', max_length=255)
    slug = models.SlugField('Slug', max_length=255, blank=True)
    description = models.TextField('Описание', blank=True)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=ListingStatus.choices,
        default=ListingStatus.DRAFT,
    )
    photos = models.JSONField('Фотографии', default=list, blank=True)
    characteristics = models.JSONField('Характеристики', default=dict, blank=True)
    min_stay_nights = models.PositiveIntegerField('Мин. срок аренды (суток)', default=1)
    min_age = models.PositiveIntegerField('Мин. возраст', null=True, blank=True)
    license_required = models.BooleanField('Требуются права/лицензия', default=False)
    usage_rules = models.TextField('Правила использования', blank=True)
    seasonality = models.JSONField('Сезонность', default=dict, blank=True)
    booking_step_minutes = models.PositiveIntegerField('Шаг бронирования (мин)', default=1440)
    allowed_durations = models.JSONField('Допустимые длительности', default=list, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    published_at = models.DateTimeField('Опубликовано', null=True, blank=True)

    class Meta:
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'

    def __str__(self):
        return self.title


class ApartmentListing(Listing):
    address = models.CharField('Адрес', max_length=512)
    floor = models.IntegerField('Этаж', null=True, blank=True)
    rooms = models.PositiveIntegerField('Комнат', default=1)
    area_sqm = models.DecimalField('Площадь (м²)', max_digits=7, decimal_places=2, null=True, blank=True)
    amenities = models.JSONField('Удобства', default=list, blank=True)

    class Meta:
        verbose_name = 'Объявление: квартира'
        verbose_name_plural = 'Объявления: квартиры'


class YachtListing(Listing):
    marina = models.CharField('Марина / база', max_length=255)
    yacht_name = models.CharField('Название яхты', max_length=255, blank=True)
    registration_number = models.CharField('Рег. номер', max_length=64, blank=True)
    length_ft = models.DecimalField('Длина (ft)', max_digits=6, decimal_places=2, null=True, blank=True)
    capacity = models.PositiveIntegerField('Вместимость', null=True, blank=True)
    cabins = models.PositiveIntegerField('Кают', null=True, blank=True)
    requires_captain = models.BooleanField('Требуется капитан', default=False)
    crew_included = models.BooleanField('Экипаж включён', default=False)

    class Meta:
        verbose_name = 'Объявление: яхта'
        verbose_name_plural = 'Объявления: яхты'


class UnitStatus(models.TextChoices):
    AVAILABLE = 'available', 'Доступна'
    RENTED = 'rented', 'В аренде'
    MAINTENANCE = 'maintenance', 'На ТО'
    BROKEN = 'broken', 'Сломана'
    UNAVAILABLE = 'unavailable', 'Недоступна'


class ListingUnit(models.Model):
    """Конкретная единица объекта (квартира по адресу / конкретная яхта)."""

    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='units',
        verbose_name='Объявление',
    )
    inventory_number = models.CharField('Инвентарный номер', max_length=64)
    status = models.CharField(
        'Статус',
        max_length=16,
        choices=UnitStatus.choices,
        default=UnitStatus.AVAILABLE,
    )
    notes = models.TextField('Заметки', blank=True)
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Единица объекта'
        verbose_name_plural = 'Единицы объектов'
        unique_together = [('listing', 'inventory_number')]

    def __str__(self):
        return f'{self.listing.title} #{self.inventory_number}'


class UnavailabilityReason(models.TextChoices):
    MAINTENANCE = 'maintenance', 'ТО'
    BREAKDOWN = 'breakdown', 'Поломка'
    SEASONAL = 'seasonal', 'Сезонное закрытие'
    QUARANTINE = 'quarantine', 'Карантин'
    OTHER = 'other', 'Прочее'


class UnitAvailabilityBlock(models.Model):
    unit = models.ForeignKey(
        ListingUnit,
        on_delete=models.CASCADE,
        related_name='availability_blocks',
        verbose_name='Единица',
    )
    starts_at = models.DateTimeField('Начало')
    ends_at = models.DateTimeField('Конец')
    reason = models.CharField('Причина', max_length=16, choices=UnavailabilityReason.choices)
    comment = models.TextField('Комментарий', blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_availability_blocks',
        verbose_name='Создал',
    )
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Блокировка доступности'
        verbose_name_plural = 'Блокировки доступности'

    def __str__(self):
        return f'{self.unit} [{self.starts_at} — {self.ends_at}]'
