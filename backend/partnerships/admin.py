from django.contrib import admin

from .models import (
    AgentBranchAccess,
    AgentInvitation,
    AgentOwnerPartnership,
    PaidCatalogAccess,
)


class AgentBranchAccessInline(admin.TabularInline):
    model = AgentBranchAccess
    extra = 1
    raw_id_fields = ('branch',)


@admin.register(AgentOwnerPartnership)
class AgentOwnerPartnershipAdmin(admin.ModelAdmin):
    list_display = ('agent', 'owner', 'status', 'agent_commission_percent', 'approved_at')
    list_filter = ('status',)
    search_fields = ('agent__user__email', 'owner__company_name')
    raw_id_fields = ('agent', 'owner', 'approved_by')
    inlines = [AgentBranchAccessInline]


@admin.register(AgentBranchAccess)
class AgentBranchAccessAdmin(admin.ModelAdmin):
    list_display = ('partnership', 'branch')
    raw_id_fields = ('partnership', 'branch')


@admin.register(AgentInvitation)
class AgentInvitationAdmin(admin.ModelAdmin):
    list_display = ('owner', 'agent', 'agent_email', 'status', 'created_at')
    list_filter = ('status',)
    raw_id_fields = ('owner', 'agent')


@admin.register(PaidCatalogAccess)
class PaidCatalogAccessAdmin(admin.ModelAdmin):
    list_display = ('user', 'target', 'paid_until', 'amount')
    list_filter = ('target',)
    raw_id_fields = ('user',)
