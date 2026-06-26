from django.contrib import admin

from .models import (
    Addon,
    Feature,
    PlanFeature,
    Subscription,
    SubscriptionAddon,
    SubscriptionPlan,
    SubscriptionUsage,
)


class PlanFeatureInline(admin.TabularInline):
    model = PlanFeature
    extra = 1
    raw_id_fields = ('feature',)


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'value_type', 'is_active')
    list_filter = ('value_type', 'is_active')
    search_fields = ('code', 'name')


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'code',
        'plan_type',
        'price_monthly',
        'price_yearly',
        'secure_deal_commission_percent',
        'is_active',
        'sort_order',
    )
    list_filter = ('plan_type', 'is_active')
    search_fields = ('name', 'code')
    inlines = [PlanFeatureInline]


@admin.register(PlanFeature)
class PlanFeatureAdmin(admin.ModelAdmin):
    list_display = ('plan', 'feature', 'is_enabled', 'limit_value')
    list_filter = ('is_enabled', 'plan__plan_type')
    raw_id_fields = ('plan', 'feature')


@admin.register(Addon)
class AddonAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'price_monthly', 'applicable_plan_types', 'is_active')
    list_filter = ('is_active',)


class SubscriptionAddonInline(admin.TabularInline):
    model = SubscriptionAddon
    extra = 0
    raw_id_fields = ('addon',)


class SubscriptionUsageInline(admin.TabularInline):
    model = SubscriptionUsage
    extra = 0


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'billing_period', 'current_period_end')
    list_filter = ('status', 'billing_period', 'plan__plan_type')
    search_fields = ('user__email',)
    raw_id_fields = ('user', 'plan')
    inlines = [SubscriptionAddonInline, SubscriptionUsageInline]


@admin.register(SubscriptionUsage)
class SubscriptionUsageAdmin(admin.ModelAdmin):
    list_display = ('subscription', 'metric', 'current_count', 'limit_value', 'period_start')
    list_filter = ('metric',)
