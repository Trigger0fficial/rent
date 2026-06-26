from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import AdminStaff, AgentProfile, EmployeeProfile, OwnerProfile, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'phone', 'birth_date', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'is_superuser')
    search_fields = ('email', 'username', 'phone')
    ordering = ('-date_joined',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Контакты', {'fields': ('phone',)}),
        ('Персональные данные', {'fields': ('middle_name', 'birth_date')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Контакты', {'fields': ('phone',)}),
        ('Персональные данные', {'fields': ('middle_name', 'birth_date')}),
    )


@admin.register(OwnerProfile)
class OwnerProfileAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'user', 'inn', 'is_verified', 'created_at')
    list_filter = ('is_verified', 'hide_platform_brand')
    search_fields = ('company_name', 'user__email', 'inn')
    raw_id_fields = ('user',)


@admin.register(AgentProfile)
class AgentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'region', 'specialization', 'rating', 'is_verified')
    list_filter = ('is_verified', 'region')
    search_fields = ('user__email', 'region', 'specialization')
    raw_id_fields = ('user',)


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'owner', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('user__email', 'owner__company_name')
    raw_id_fields = ('user', 'owner', 'created_by')


@admin.register(AdminStaff)
class AdminStaffAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_active', 'created_at')
    list_filter = ('role', 'is_active')
    search_fields = ('user__email',)
    raw_id_fields = ('user',)
