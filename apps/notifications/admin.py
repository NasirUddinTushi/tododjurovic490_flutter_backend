from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Device, Notification


@admin.register(Device)
class DeviceAdmin(ModelAdmin):
    list_display = ('user', 'token_preview', 'created_at', 'last_seen')
    list_filter = ('created_at', 'last_seen')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'token')
    readonly_fields = ('created_at', 'last_seen')
    ordering = ('-created_at',)

    def token_preview(self, obj):
        return obj.token[:20] + '...' if len(obj.token) > 20 else obj.token
    token_preview.short_description = 'Token'


@admin.register(Notification)
class NotificationAdmin(ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'title', 'body')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    fieldsets = (
        ('Notification Details', {
            'fields': ('user', 'title', 'body', 'data')
        }),
        ('Status', {
            'fields': ('is_read', 'created_at'),
            'classes': ('collapse',)
        }),
    )
