from django.contrib import admin

from .models import Branch, EmployeeBranchAssignment


class EmployeeBranchAssignmentInline(admin.TabularInline):
    model = EmployeeBranchAssignment
    extra = 1
    raw_id_fields = ('employee',)


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'owner', 'is_active', 'created_at')
    list_filter = ('is_active', 'city')
    search_fields = ('name', 'city', 'address', 'owner__company_name')
    raw_id_fields = ('owner',)
    inlines = [EmployeeBranchAssignmentInline]


@admin.register(EmployeeBranchAssignment)
class EmployeeBranchAssignmentAdmin(admin.ModelAdmin):
    list_display = ('employee', 'branch', 'assigned_at')
    raw_id_fields = ('employee', 'branch')
