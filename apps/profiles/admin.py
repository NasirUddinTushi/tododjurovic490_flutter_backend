from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import PrivacyPolicy, TermsAndConditions, FAQ


@admin.register(PrivacyPolicy)
class PrivacyPolicyAdmin(ModelAdmin):
    list_display = ('content_preview', 'has_file', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('content',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-updated_at',)

    fieldsets = (
        ('Content', {
            'fields': ('content', 'file')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def content_preview(self, obj):
        return obj.content[:50] + '...' if obj.content and len(obj.content) > 50 else obj.content or 'No content'
    content_preview.short_description = 'Content Preview'

    def has_file(self, obj):
        return 'Yes' if obj.file else 'No'
    has_file.short_description = 'Has File'


# Register your models here.
@admin.register(TermsAndConditions)
class TermsAndConditionsAdmin(ModelAdmin):
    list_display = ('content_preview', 'has_file', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('content',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-updated_at',)

    fieldsets = (
        ('Content', {
            'fields': ('content', 'file')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def content_preview(self, obj):
        return obj.content[:50] + '...' if obj.content and len(obj.content) > 50 else obj.content or 'No content'
    content_preview.short_description = 'Content Preview'

    def has_file(self, obj):
        return 'Yes' if obj.file else 'No'
    has_file.short_description = 'Has File'


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ('question', 'answer_preview', 'created_at', 'updated_at')
    search_fields = ('question', 'answer')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)

    fieldsets = (
        ('FAQ Details', {
            'fields': ('question', 'answer')
        }),
    )

    def answer_preview(self, obj):
        return obj.answer[:50] + '...' if len(obj.answer) > 50 else obj.answer
    answer_preview.short_description = 'Answer Preview'
