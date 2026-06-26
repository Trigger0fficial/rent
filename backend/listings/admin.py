from django.contrib import admin

from .models import (
    ApartmentListing,
    Category,
    Listing,
    ListingUnit,
    UnitAvailabilityBlock,
    YachtListing,
)


class ListingUnitInline(admin.TabularInline):
    model = ListingUnit
    extra = 1


class UnitAvailabilityBlockInline(admin.TabularInline):
    model = UnitAvailabilityBlock
    extra = 0
    raw_id_fields = ('created_by',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'name')


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'owner', 'branch', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'slug', 'owner__company_name')
    raw_id_fields = ('owner', 'branch', 'category')
    inlines = [ListingUnitInline]


@admin.register(ApartmentListing)
class ApartmentListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'address', 'rooms', 'area_sqm', 'status', 'owner')
    list_filter = ('status', 'rooms')
    search_fields = ('title', 'address')
    raw_id_fields = ('owner', 'branch', 'category')
    inlines = [ListingUnitInline]


@admin.register(YachtListing)
class YachtListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'marina', 'yacht_name', 'length_ft', 'status', 'owner')
    list_filter = ('status', 'requires_captain')
    search_fields = ('title', 'marina', 'yacht_name')
    raw_id_fields = ('owner', 'branch', 'category')
    inlines = [ListingUnitInline]


@admin.register(ListingUnit)
class ListingUnitAdmin(admin.ModelAdmin):
    list_display = ('inventory_number', 'listing', 'status', 'updated_at')
    list_filter = ('status',)
    search_fields = ('inventory_number', 'listing__title')
    raw_id_fields = ('listing',)
    inlines = [UnitAvailabilityBlockInline]


@admin.register(UnitAvailabilityBlock)
class UnitAvailabilityBlockAdmin(admin.ModelAdmin):
    list_display = ('unit', 'starts_at', 'ends_at', 'reason')
    list_filter = ('reason',)
    raw_id_fields = ('unit', 'created_by')
