from django.contrib import admin

from .models import Notification, NotificationPreference, NotificationTemplate


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ('code', 'event', 'channel', 'is_active')
    list_filter = ('event', 'channel', 'is_active')
    search_fields = ('code', 'subject')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'title', 'event', 'channel', 'status', 'created_at')
    list_filter = ('event', 'channel', 'status')
    search_fields = ('recipient__email', 'title')
    raw_id_fields = ('recipient',)


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'channel', 'is_enabled')
    list_filter = ('event', 'channel', 'is_enabled')
    raw_id_fields = ('user',)
