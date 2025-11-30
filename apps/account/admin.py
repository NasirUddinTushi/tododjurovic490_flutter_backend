from django.contrib import admin
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin
from unfold.admin import ModelAdmin
from .models import User, PasswordResetOTP

admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(UserAdmin, ModelAdmin):
    list_display = ('email', 'first_name', 'last_name', 'date_joined')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    list_per_page = 20
    list_filter = ('is_staff', 'is_active', 'is_superuser', 'date_joined')

    fieldsets = (
        (None, {
            'fields': ('email', 'first_name', 'last_name', 'password')
        }),
        ('Permissions', {
            'fields': ('is_staff', 'is_active', 'is_superuser')
        }),
        ('Important dates', {
            'fields': ('date_joined', 'last_login')
        }),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2')
        }),
    )


@admin.register(PasswordResetOTP)
class PasswordResetOTPAdmin(ModelAdmin):
    list_display = ('user', 'code', 'is_used', 'is_verified', 'created_at', 'expires_at')
    list_filter = ('is_used', 'is_verified', 'created_at', 'expires_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'code')
    readonly_fields = ('created_at', 'expires_at')
    ordering = ('-created_at',)
