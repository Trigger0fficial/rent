from django.contrib import admin

from .models import OwnerShowcase, ShowcaseApplication, ShowcaseWidget


@admin.register(OwnerShowcase)
class OwnerShowcaseAdmin(admin.ModelAdmin):
    list_display = ('owner', 'slug', 'is_published', 'updated_at')
    list_filter = ('is_published',)
    search_fields = ('slug', 'owner__company_name')
    raw_id_fields = ('owner',)


@admin.register(ShowcaseWidget)
class ShowcaseWidgetAdmin(admin.ModelAdmin):
    list_display = ('owner', 'widget_type', 'embed_token', 'is_active')
    list_filter = ('widget_type', 'is_active')
    raw_id_fields = ('owner',)


@admin.register(ShowcaseApplication)
class ShowcaseApplicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'region', 'status', 'moderated_by', 'created_at')
    list_filter = ('status',)
    search_fields = ('title', 'owner__company_name', 'region')
    raw_id_fields = ('owner', 'moderated_by')
    readonly_fields = ('created_at', 'updated_at')
