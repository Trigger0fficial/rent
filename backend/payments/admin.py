from django.contrib import admin

from .models import (
    AgentPayout,
    AgentPlatformCommission,
    BalanceAccount,
    BalanceTransaction,
    FinancialDocument,
    SecureDealPayment,
    SubscriptionPayment,
)


@admin.register(SubscriptionPayment)
class SubscriptionPaymentAdmin(admin.ModelAdmin):
    list_display = ('subscription', 'amount', 'status', 'paid_at', 'created_at')
    list_filter = ('status',)
    raw_id_fields = ('subscription',)


@admin.register(SecureDealPayment)
class SecureDealPaymentAdmin(admin.ModelAdmin):
    list_display = ('deal', 'payment_type', 'amount', 'status', 'paid_at')
    list_filter = ('status', 'payment_type')
    raw_id_fields = ('deal',)


@admin.register(AgentPlatformCommission)
class AgentPlatformCommissionAdmin(admin.ModelAdmin):
    list_display = ('deal', 'agent', 'rate_percent', 'amount', 'status', 'charged_at')
    list_filter = ('status',)
    raw_id_fields = ('deal', 'agent')


@admin.register(AgentPayout)
class AgentPayoutAdmin(admin.ModelAdmin):
    list_display = ('owner', 'agent', 'total_amount', 'status', 'period_start', 'period_end')
    list_filter = ('status',)
    raw_id_fields = ('owner', 'agent')


@admin.register(FinancialDocument)
class FinancialDocumentAdmin(admin.ModelAdmin):
    list_display = ('document_type', 'content_type', 'object_id', 'created_at')
    list_filter = ('document_type',)


@admin.register(BalanceAccount)
class BalanceAccountAdmin(admin.ModelAdmin):
    list_display = ('id', 'owner', 'agent', 'available_amount', 'frozen_amount', 'currency', 'updated_at')
    list_filter = ('currency',)
    raw_id_fields = ('owner', 'agent')


@admin.register(BalanceTransaction)
class BalanceTransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'account', 'deal', 'transaction_type', 'amount', 'created_at')
    list_filter = ('transaction_type',)
    raw_id_fields = ('account', 'deal')
