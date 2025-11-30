from django.contrib import admin
from unfold.admin import ModelAdmin

# Register your models here.
from .models import GroupMessage, Poll, PollOption, Vote


@admin.register(GroupMessage)
class GroupMessageAdmin(ModelAdmin):
    list_display = ('user', 'group_trip_name', 'text', 'timestamp')
    list_filter = ('timestamp', 'group')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'text', 'group__trip_name')
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)

    def group_trip_name(self, obj):
        return obj.group.trip_name or f"Trip {obj.group.id}"
    group_trip_name.short_description = 'Trip'


@admin.register(Poll)
class PollAdmin(ModelAdmin):
    list_display = ('question', 'group_trip_name', 'created_by', 'created_at')
    list_filter = ('created_at', 'group')
    search_fields = ('question', 'created_by__email', 'created_by__first_name', 'created_by__last_name', 'group__trip_name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    def group_trip_name(self, obj):
        return obj.group.trip_name or f"Trip {obj.group.id}"
    group_trip_name.short_description = 'Trip'


@admin.register(PollOption)
class PollOptionAdmin(ModelAdmin):
    list_display = ('text', 'poll_question', 'vote_count')
    list_filter = ('poll__created_at',)
    search_fields = ('text', 'poll__question')
    readonly_fields = ('vote_count',)

    def poll_question(self, obj):
        return obj.poll.question
    poll_question.short_description = 'Poll Question'


@admin.register(Vote)
class VoteAdmin(ModelAdmin):
    list_display = ('user', 'option_text', 'poll_question', 'created_at')
    list_filter = ('created_at', 'option__poll')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'option__text', 'option__poll__question')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    def option_text(self, obj):
        return obj.option.text
    option_text.short_description = 'Option'

    def poll_question(self, obj):
        return obj.option.poll.question
    poll_question.short_description = 'Poll'