from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import Blog
from unfold.admin import ModelAdmin
from apps.account.models import User


# Register your models here.
@admin.register(Blog)
class BlogAdmin(ModelAdmin):
    list_display = ('title', 'user', 'created_at', 'updated_at', 'image_preview')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('title', 'user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)

    fieldsets = (
        ('Blog Information', {
            'fields': ('user', 'title', 'content', 'image')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def image_preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" style="max-height: 50px; max-width: 50px;" />')
        return "No Image"
    image_preview.short_description = 'Image Preview'

    def save_model(self, request, obj, form, change):
        if not obj.user:
            obj.user = request.user  # automatically assign current admin
        super().save_model(request, obj, form, change)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            # Only show staff or superusers
            kwargs["queryset"] = User.objects.filter(is_staff=True) | User.objects.filter(is_superuser=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
