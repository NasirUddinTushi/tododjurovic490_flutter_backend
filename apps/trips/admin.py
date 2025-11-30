import json
from django.contrib import admin
from unfold.admin import ModelAdmin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import (
    TripPlan,
    TripInterest,
    TripPreference,
    TripInvitation,
    Location,
    PopularDestination,
    TripLocation,
    SlideImage,
)


@admin.register(TripPlan)
class TripPlanAdmin(ModelAdmin):
    list_display = ('id', 'trip_name', 'user_full_name', 'user_email', 'created_at', 'updated_at')
    list_filter = ('user', 'created_at')
    search_fields = ('trip_name', 'user__first_name', 'user__last_name', 'user__email')
    readonly_fields = ('code', 'created_at', 'updated_at')
    ordering = ('-created_at',)

    fieldsets = (
        ('Trip Information', {
            'fields': ('trip_name', 'user', 'image', 'code', 'members')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('',)
        }),
    )

    def user_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"
    user_full_name.short_description = 'Trip Creator'
    user_full_name.admin_order_field = 'user__first_name'

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Creator Email'
    user_email.admin_order_field = 'user__email'


@admin.register(TripPreference)
class TripPreferenceAdmin(ModelAdmin):
    list_display = ('id', 'trip_plan_name', 'user', 'travel_distance', 'trip_duration', 'budget', 'created_at')
    list_filter = ("trip_plan", "trip_duration", "budget", "created_at")
    search_fields = ('trip_plan__trip_name', 'user__first_name', 'user__last_name', 'user__email')
    readonly_fields = ('created_at', 'formatted_preferred_locations', 'formatted_available_dates', 'formatted_interests')
    ordering = ('-created_at',)

    fieldsets = (
        ('Trip Information', {
            'fields': ('trip_plan', 'user')
        }),
        ('Travel Details', {
            'fields': ('travel_distance', 'trip_duration', 'budget')
        }),
        ('Locations & Dates', {
            'fields': ('preferred_locations', 'formatted_preferred_locations', 'available_dates', 'formatted_available_dates')
        }),
        ('Interests', {
            'fields': ('interests', 'formatted_interests')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def trip_plan_name(self, obj):
        return obj.trip_plan.trip_name or "Unnamed Trip"
    trip_plan_name.short_description = 'Trip Name'
    # trip_plan_name.admin_order_field = 'trip_plan__trip_name'

    # user first name last name
    # def user_email(self, obj):
    #     return obj.user.email
    # user_email.short_description = 'Email'
    # user_email.admin_order_field = 'user__email'

    def formatted_preferred_locations(self, obj):
        if obj.preferred_locations:
            try:
                locations = json.loads(obj.preferred_locations) if isinstance(obj.preferred_locations, str) else obj.preferred_locations
                if isinstance(locations, list):
                    return format_html(
                        '<ul>{}</ul>',
                        ''.join([f'<li>{location}</li>' for location in locations])
                    )
                elif isinstance(locations, dict):
                    return format_html(
                        '<ul>{}</ul>',
                        ''.join([f'<li><strong>{k}:</strong> {v}</li>' for k, v in locations.items()])
                    )
                else:
                    return str(locations)
            except (json.JSONDecodeError, TypeError):
                return str(obj.preferred_locations)
        return "No locations specified"
    formatted_preferred_locations.short_description = 'Preferred Locations (Formatted)'

    def formatted_available_dates(self, obj):
        if obj.available_dates:
            try:
                dates = json.loads(obj.available_dates) if isinstance(obj.available_dates, str) else obj.available_dates
                if isinstance(dates, list):
                    return format_html(
                        '<ul>{}</ul>',
                        ''.join([f'<li>{date}</li>' for date in dates])
                    )
                elif isinstance(dates, dict):
                    return format_html(
                        '<ul>{}</ul>',
                        ''.join([f'<li><strong>{k}:</strong> {v}</li>' for k, v in dates.items()])
                    )
                else:
                    return str(dates)
            except (json.JSONDecodeError, TypeError):
                return str(obj.available_dates)
        return "No dates specified"
    formatted_available_dates.short_description = 'Available Dates (Formatted)'

    def formatted_interests(self, obj):
        if obj.interests:
            try:
                interests = json.loads(obj.interests) if isinstance(obj.interests, str) else obj.interests
                if isinstance(interests, list):
                    # Map interest codes to readable names
                    interest_map = dict(TripPreference.INTEREST_CHOICES)
                    formatted_interests = []
                    for interest in interests:
                        display_name = interest_map.get(interest, interest)
                        formatted_interests.append(f'<li>{display_name}</li>')
                    return format_html('<ul>{}</ul>', ''.join(formatted_interests))
                elif isinstance(interests, dict):
                    return format_html(
                        '<ul>{}</ul>',
                        ''.join([f'<li><strong>{k}:</strong> {v}</li>' for k, v in interests.items()])
                    )
                else:
                    return str(interests)
            except (json.JSONDecodeError, TypeError):
                return str(obj.interests)
        return "No interests specified"
    formatted_interests.short_description = 'Interests (Formatted)'


@admin.register(TripInterest)
class TripInterestAdmin(ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name',)
    ordering = ('-created_at',)


@admin.register(TripInvitation)
class TripInvitationAdmin(ModelAdmin):
    list_display = ('trip_plan_name', 'inviter_full_name', 'invitee_full_name', 'status', 'invited_at')
    list_filter = ('status', 'invited_at', 'trip_plan__trip_name')
    search_fields = ('trip_plan__trip_name', 'inviter__first_name', 'inviter__last_name', 'invitee__first_name', 'invitee__last_name')
    readonly_fields = ('invited_at', 'responded_at')
    ordering = ('-invited_at',)

    fieldsets = (
        ('Trip Information', {
            'fields': ('trip_plan',)
        }),
        ('Inviter Information', {
            'fields': ('inviter',)
        }),
        ('Invitee Information', {
            'fields': ('invitee',)
        }),
        ('Status & Timestamps', {
            'fields': ('status', 'invited_at', 'responded_at'),
            'classes': ('collapse',)
        }),
    )

    def trip_plan_name(self, obj):
        return obj.trip_plan.trip_name or "Unnamed Trip"
    trip_plan_name.short_description = 'Trip Name'
    trip_plan_name.admin_order_field = 'trip_plan__trip_name'

    def inviter_full_name(self, obj):
        return f"{obj.inviter.first_name} {obj.inviter.last_name}"
    inviter_full_name.short_description = 'Inviter Name'
    inviter_full_name.admin_order_field = 'inviter__first_name'

    def invitee_full_name(self, obj):
        return f"{obj.invitee.first_name} {obj.invitee.last_name}"
    invitee_full_name.short_description = 'Invitee Name'
    invitee_full_name.admin_order_field = 'invitee__first_name'


@admin.register(Location)
class LocationAdmin(ModelAdmin):
    list_display = ("id", "city_name", "populer_destination_count", "image_preview")
    search_fields = ('city_name',)
    ordering = ('city_name',)

    def populer_destination_count(self, obj):
        return obj.popular_destinations.count()

    populer_destination_count.short_description = "Destination Couont"

    def image_preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image}" style="max-height: 200px; max-width: 200px;" />')
        return "No Image"
    image_preview.short_description = 'Image Preview'


@admin.register(PopularDestination)
class PopularDestinationAdmin(ModelAdmin):
    list_display = ('name', 'location_city_name', 'image_tag')
    search_fields = ('name', 'location__city_name')
    ordering = ('name',)
    list_filter = ('location',)
    list_filter_sheet = False
    # fieldsets = (
    #     ('Destination Information', {
    #         'fields': ('location', 'name', 'image', 'image_tag')
    #     }),
    # )

    def location_city_name(self, obj):
        return obj.location.city_name
    location_city_name.short_description = 'City Name'
    location_city_name.admin_order_field = 'location__city_name'

    def image_tag(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image}" style="max-height: 100px; max-width: 100px;" />')
        return "No Image"
    image_tag.short_description = 'Image'


@admin.register(TripLocation)
class TripLocationAdmin(ModelAdmin):
    list_display = ('location_city', 'trip_plan_name', 'like_count')
    list_filter = ('location', 'trip_plan')
    search_fields = ('location__city_name', 'trip_plan__trip_name')
    readonly_fields = ('like_count',)
    ordering = ('-id',)

    fieldsets = (
        ('Trip & Location', {
            'fields': ('trip_plan', 'trip_preference', 'location')
        }),
        ('Likes', {
            'fields': ('liked_users', 'like_count'),
            'classes': ('collapse',)
        }),
    )

    def location_city(self, obj):
        return obj.location.city_name
    location_city.short_description = 'City'

    def trip_plan_name(self, obj):
        return obj.trip_plan.trip_name or f"Trip {obj.trip_plan.id}"
    trip_plan_name.short_description = 'Trip Name'


@admin.register(SlideImage)
class SlideImageAdmin(ModelAdmin):
    list_display = ('id', 'is_show', 'created_at', 'image_preview')
    list_filter = ('is_show', 'created_at')
    search_fields = ('slide_image',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    fieldsets = (
        ('Image Details', {
            'fields': ('slide_image', 'is_show')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def image_preview(self, obj):
        if obj.slide_image:
            return mark_safe(f'<img src="{obj.slide_image.url}" style="max-height: 100px; max-width: 100px;" />')
        return "No Image"
    image_preview.short_description = 'Image Preview'
