from django.contrib import admin

from .models import CheckInReport, Deal, DealStatusHistory, Tenant


class DealStatusHistoryInline(admin.TabularInline):
    model = DealStatusHistory
    extra = 0
    readonly_fields = ('from_status', 'to_status', 'changed_by', 'comment', 'created_at')
    can_delete = False


class CheckInReportInline(admin.TabularInline):
    model = CheckInReport
    extra = 0
    raw_id_fields = ('created_by',)


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email', 'created_at')
    search_fields = ('full_name', 'phone', 'email')


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'listing',
        'tenant',
        'owner',
        'agent',
        'status',
        'payment_method',
        'total_amount',
        'residents_count',
        'start_at',
    )
    list_filter = ('status', 'payment_method', 'source', 'currency')
    search_fields = ('tenant__full_name', 'listing__title', 'owner__company_name')
    raw_id_fields = ('listing', 'unit', 'tenant', 'owner', 'agent', 'created_by_employee')
    date_hierarchy = 'start_at'
    inlines = [DealStatusHistoryInline, CheckInReportInline]


@admin.register(DealStatusHistory)
class DealStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('deal', 'from_status', 'to_status', 'changed_by', 'created_at')
    raw_id_fields = ('deal', 'changed_by')


@admin.register(CheckInReport)
class CheckInReportAdmin(admin.ModelAdmin):
    list_display = ('deal', 'report_type', 'created_by', 'created_at')
    list_filter = ('report_type',)
    raw_id_fields = ('deal', 'created_by')
