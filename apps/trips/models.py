import random
import string
import uuid
from django.db import models, IntegrityError
from apps.account.models import User


class TripPlan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trips')  # creator of the trip
    trip_name = models.CharField(max_length=255, null=True, blank=True)
    image = models.ImageField(upload_to='trip_plans/', null=True, blank=True)
    members = models.ManyToManyField(User, related_name='joined_trips', blank=True)
    code = models.CharField(max_length=6, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def generate_unique_code(self):
        max_attempts = 100  # Prevent infinite loops
        for attempt in range(max_attempts):
            code = ''.join(random.choices(string.digits, k=6))
            # Check if code exists in database
            if not TripPlan.objects.filter(code=code).exists():
                return code
        # If we've exhausted all attempts, try UUID-based approach
        return self.generate_uuid_based_code()

    def generate_uuid_based_code(self):
        # Generate a code based on UUID to ensure uniqueness
        max_attempts = 50
        for attempt in range(max_attempts):
            # Generate a UUID and take first 6 characters, convert to uppercase
            uuid_code = str(uuid.uuid4()).replace('-', '')[:6].upper()
            # Check if code exists in database
            if not TripPlan.objects.filter(code=uuid_code).exists():
                return uuid_code
        # If still can't generate, raise error
        raise ValueError("Unable to generate unique code after maximum attempts")

    def save(self, *args, **kwargs):
        if not self.code:
            # Use retry logic to handle race conditions
            max_save_attempts = 10
            for attempt in range(max_save_attempts):
                try:
                    self.code = self.generate_unique_code()
                    super().save(*args, **kwargs)
                    # Ensure the creator is also in the members list
                    self.members.add(self.user)
                    return
                except IntegrityError as e:
                    if 'code' in str(e) and attempt < max_save_attempts - 1:
                        # Code collision, try again
                        continue
                    else:
                        # Re-raise if it's not a code collision or we've exhausted attempts
                        raise
        else:
            super().save(*args, **kwargs)
            # Ensure the creator is also in the members list
            self.members.add(self.user)

    def __str__(self):
        return f"{self.trip_name} {self.id}"


class TripInterest(models.Model):
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# Location Model
class Location(models.Model):
    city_name = models.CharField(max_length=150, unique=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    image = models.URLField(blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "locations"

    def __str__(self):
        return self.city_name


class TripPreference(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="trip_preferences")
    trip_plan = models.ForeignKey(TripPlan, on_delete=models.CASCADE, related_name="trip_preferences")
    travel_distance = models.PositiveIntegerField(default=0)
    preferred_locations = models.ManyToManyField(Location, related_name="trip_preferences", blank=True)
    trip_duration = models.PositiveIntegerField(help_text="Duration in days", default=1)
    available_dates = models.JSONField(blank=True, null=True)
    budget = models.PositiveIntegerField(blank=True, null=True)
    interests = models.ManyToManyField(TripInterest, related_name="trip_preferences", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Preferences for {self.trip_plan.trip_name} by {self.user.first_name} {self.user.last_name}"


class TripInvitation(models.Model):
    trip_plan = models.ForeignKey(TripPlan, on_delete=models.CASCADE, related_name="invitations")
    inviter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_invitations")
    invitee = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_invitations")
    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("accepted", "Accepted"),
            ("declined", "Declined")
        ],
        default="pending"
    )
    invited_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('trip_plan', 'inviter', 'invitee')

    def __str__(self):
        return f"Invitation10nInvitation from {self.inviter.email} to {self.invitee.email} for {self.trip_plan.trip_name}"


class PopularDestination(models.Model):
    location = models.ForeignKey(Location, related_name='popular_destinations', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    image = models.URLField(blank=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} in {self.location.city_name}"


class TripLocation(models.Model):
    trip_plan = models.ForeignKey(TripPlan, on_delete=models.CASCADE, related_name="trip_locations")
    trip_preference = models.ForeignKey(TripPreference, on_delete=models.CASCADE, related_name="trip_locations", null=True, blank=True)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    liked_users = models.ManyToManyField(User, related_name="liked_trip_locations", blank=True)
    like_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('trip_plan', 'location')

    def __str__(self):
        if self.trip_preference and self.trip_preference.user:
            return f"{self.location.city_name} - {self.trip_preference.user.email}"
        return f"{self.location.city_name} - {self.trip_plan.trip_name}"


class SlideImage(models.Model):
    slide_image = models.ImageField(upload_to='slide_images/')
    created_at = models.DateTimeField(auto_now_add=True)
    is_show = models.BooleanField(default=True)

    def __str__(self):
        return f"Slide Image{self.id} - {self.slide_image.url}"
