from rest_framework import serializers
from apps.account.models import User
from .models import (
    TripPlan,
    TripPreference,
    Location,
    PopularDestination,
    TripInterest,
    SlideImage,
    TripLocation,
)


class LocationPrimaryKeyField(serializers.PrimaryKeyRelatedField):
    def to_internal_value(self, data):
        # Handle None or empty data
        if data is None or data == []:
            return []
        # Handle both string and integer inputs
        if isinstance(data, list):
            # Handle list of values
            converted_data = []
            for item in data:
                if isinstance(item, str):
                    try:
                        converted_data.append(int(item))
                    except (ValueError, TypeError):
                        raise serializers.ValidationError(f"Invalid location ID format: {item}")
                else:
                    converted_data.append(item)
            return super().to_internal_value(converted_data)
        elif isinstance(data, str):
            try:
                data = int(data)
            except (ValueError, TypeError):
                raise serializers.ValidationError("Invalid location ID format.")
        return super().to_internal_value(data)


class TripPlanSerializer(serializers.ModelSerializer):
    creator = serializers.CharField(source='user.email', read_only=True)
    members = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = TripPlan
        fields = ['id', 'creator', 'trip_name', 'image', 'code', 'members', 'created_at', 'updated_at']
        read_only_fields = ['id', 'creator', 'code', 'members', 'created_at', 'updated_at']


class TripInterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = TripInterest
        fields = ['id', 'name']


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'country', 'city_name', 'image', 'description', 'latitude', 'longitude']


class LocationSerializerWithTripLocation(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'city_name']


class TripPreferenceSerializer(serializers.ModelSerializer):
    interests = TripInterestSerializer(many=True, read_only=True)
    preferred_locations = LocationSerializer(many=True, read_only=True)
    # Add a field to handle preferred_locations as IDs during input
    preferred_location_ids = LocationPrimaryKeyField(
        many=True,
        queryset=Location.objects.all(),
        required=False,
        write_only=True
    )
    # Add a field to handle interests as IDs during input
    interest_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=TripInterest.objects.all(),
        required=False,
        write_only=True
    )

    class Meta:
        model = TripPreference
        fields = [
            'id',
            'user',
            'trip_plan',
            'travel_distance',
            'preferred_locations',
            'preferred_location_ids',
            'trip_duration',
            'available_dates',
            'budget',
            'interests',
            'interest_ids',
        ]
        read_only_fields = ['id', 'user', 'trip_plan']

    def validate_preferred_location_ids(self, value):
        # PrimaryKeyRelatedField already validates that the values are valid Location objects
        # We just need to ensure it's a list (which it should be for many=True)
        if value is not None and not isinstance(value, list):
            raise serializers.ValidationError("Preferred locations must be a list.")
        return value

    def validate_available_dates(self, value):
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError("Available dates must be a non-empty list.")
        return value

    def validate_interest_ids(self, value):
        if value is not None and not isinstance(value, list):
            raise serializers.ValidationError("Interests must be a list.")
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        trip_plan = self.context['trip_plan']
        validated_data.pop('trip_plan', None)  # Remove trip_plan if present

        # Extract preferred_locations and interest_ids before creating the object
        preferred_locations = validated_data.pop('preferred_location_ids', [])
        interest_ids = validated_data.pop('interest_ids', [])

        # Create the TripPreference object
        trip_preference = TripPreference.objects.create(user=user, trip_plan=trip_plan, **validated_data)

        # Set the preferred_locations ManyToManyField
        if preferred_locations:
            trip_preference.preferred_locations.set(preferred_locations)
            # Create TripLocation objects for each preferred location
            for location in preferred_locations:
                TripLocation.objects.get_or_create(
                    trip_plan=trip_plan,
                    location=location,
                    defaults={'trip_preference': trip_preference}
                )

        # Handle interests - set the interest objects directly
        if interest_ids:
            trip_preference.interests.set(interest_ids)

        return trip_preference


class TripDetailSerializer(serializers.ModelSerializer):
    creator = serializers.CharField(source='user.email', read_only=True)
    trip_plan = TripPlanSerializer(many=True, read_only=True)
    members = serializers.StringRelatedField(many=True, read_only=True)
    trip_preferences = TripPreferenceSerializer(many=True, read_only=True)

    class Meta:
        model = TripPlan
        fields = [
            'id',
            'creator',
            'trip_plan',
            'members',
            'trip_preferences',
            'created_at',
            'updated_at',
        ]


class PopularDestinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PopularDestination
        fields = ['id', 'name', 'image']


class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'avatar']


class TripSerializer(serializers.ModelSerializer):
    created_by_you = serializers.SerializerMethodField()
    invited_by = serializers.SerializerMethodField()
    members = MemberSerializer(many=True, read_only=True)
    image = serializers.ImageField(required=False)

    class Meta:
        model = TripPlan
        fields = ['id', 'trip_name', 'image', 'created_by_you', 'invited_by', 'members']

    def get_created_by_you(self, obj):
        request = self.context.get('request')
        return obj.user == request.user

    def get_invited_by(self, obj):
        request = self.context.get('request')
        return obj.user != request.user



class SlideImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlideImage
        fields = ['id', 'slide_image']


class TripPreferenceLocationSerializer(serializers.ModelSerializer):
    locations = serializers.SerializerMethodField()

    class Meta:
        model = TripPreference
        fields = ['id', 'locations']

    def get_locations(self, obj):
        request = self.context.get('request')
        user = request.user
        results = []

        for loc in obj.preferred_locations.all():
            # Find related TripLocation object
            trip_location = TripLocation.objects.filter(
                trip_plan=obj.trip_plan,
                location=loc
            ).first()

            # Handle both FileField and plain string
            image_url = None
            if loc.image:
                if hasattr(loc.image, 'url'):
                    image_url = request.build_absolute_uri(loc.image.url)
                else:
                    # Assume it's already a string/URL
                    image_url = loc.image if loc.image.startswith('http') else request.build_absolute_uri(loc.image)

            results.append({
                "id": loc.id,
                "city_name": loc.city_name,
                "image": image_url,
                "like_count": trip_location.like_count if trip_location else 0,
                "is_liked": user in trip_location.liked_users.all() if trip_location else False,
                "description": loc.description,
            })

        return results


class TripMemberSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "full_name", "avatar"]

    def get_full_name(self, obj):
        return f"{obj.first_name or ''} {obj.last_name or ''}".strip() or obj.email


class TripLocationLikeSerializer(serializers.ModelSerializer):
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = TripLocation
        fields = ['id', 'like_count', 'is_liked']

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        return user in obj.liked_users.all()