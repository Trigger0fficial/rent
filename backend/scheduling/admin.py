from django.contrib import admin

from .models import ScheduleException, SlotBlock, SlotConfig


@admin.register(ScheduleException)
class ScheduleExceptionAdmin(admin.ModelAdmin):
    list_display = ('date', 'branch', 'unit', 'is_closed', 'title')
    list_filter = ('is_closed',)
    raw_id_fields = ('branch', 'unit')


@admin.register(SlotConfig)
class SlotConfigAdmin(admin.ModelAdmin):
    list_display = ('listing', 'day_of_week', 'booking_step_minutes', 'max_bookings_per_date')
    raw_id_fields = ('listing',)


@admin.register(SlotBlock)
class SlotBlockAdmin(admin.ModelAdmin):
    list_display = ('starts_at', 'ends_at', 'branch', 'unit', 'reason')
    raw_id_fields = ('branch', 'unit', 'created_by')
