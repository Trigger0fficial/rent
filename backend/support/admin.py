from django.contrib import admin

from .models import SupportMessage, SupportTicket


class SupportMessageInline(admin.TabularInline):
    model = SupportMessage
    extra = 1
    raw_id_fields = ('sender',)


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'subject', 'user', 'category', 'status', 'assigned_to', 'updated_at')
    list_filter = ('status', 'category')
    search_fields = ('subject', 'user__email')
    raw_id_fields = ('user', 'assigned_to')
    inlines = [SupportMessageInline]


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'sender', 'is_staff_reply', 'created_at')
    list_filter = ('is_staff_reply',)
    raw_id_fields = ('ticket', 'sender')
