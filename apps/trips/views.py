import requests
import asyncio
import httpx 
from django.core.cache import cache 
from .models import Location, PopularDestination
from django.conf import settings
from urllib.parse import quote
from django.db import IntegrityError
from django.http import response
from django.utils import timezone
from functools import reduce
from django.utils.timezone import now
from django.shortcuts import get_object_or_404
from rest_framework import status
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.validators import ValidationError
from apps.blog.models import Blog
from apps.blog.serializers import BlogSerializer
from .models import SlideImage
from .serializers import SlideImageSerializer
from apps.account.models import User

from .models import (
    TripPlan,
    TripInterest,
    TripInvitation,
    TripPreference,
    Location,
    PopularDestination,
    SlideImage,
    TripLocation,
)
from .serializers import (
    TripPlanSerializer,
    TripPreferenceSerializer,
    TripDetailSerializer,
    LocationSerializer,
    PopularDestinationSerializer,
    TripSerializer,
    TripInterestSerializer,
    TripPreferenceLocationSerializer,
    TripMemberSerializer,
    SlideImageSerializer,
    LocationSerializerWithTripLocation,
    TripLocationLikeSerializer,
)


class TripPlanView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        trips = TripPlan.objects.filter(user=request.user).order_by("-created_at")
        serializer = TripPlanSerializer(trips, many=True)
        response = {
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Trip plans retrieved successfully.",
            "data": serializer.data,
        }
        return Response(response, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = TripPlanSerializer(data=request.data)
        if serializer.is_valid():
            try:
                trip = serializer.save(user=request.user)
                response = {
                    "status": status.HTTP_201_CREATED,
                    "success": True,
                    "message": "Trip plan created successfully.",
                    "data": TripPlanSerializer(trip).data,
                }
                return Response(response, status=status.HTTP_201_CREATED)
            except IntegrityError as e:
                if "code" in str(e):
                    return Response(
                        {
                            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
                            "success": False,
                            "message": "Failed to generate unique trip code. Please try again.",
                            "error": "Code generation failed",
                        },
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )
                else:
                    return Response(
                        {
                            "status": status.HTTP_400_BAD_REQUEST,
                            "success": False,
                            "message": "Failed to create trip plan.",
                            "error": str(e),
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )
            except ValueError as e:
                if "unique code" in str(e):
                    return Response(
                        {
                            "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
                            "success": False,
                            "message": "Unable to generate unique trip code. Please try again.",
                            "error": "Code generation exhausted",
                        },
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )
                else:
                    return Response(
                        {
                            "status": status.HTTP_400_BAD_REQUEST,
                            "success": False,
                            "message": "Invalid data provided.",
                            "error": str(e),
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, trip_id):
        try:
            trip = TripPlan.objects.get(id=trip_id)
        except TripPlan.DoesNotExist:
            return Response(
                {
                    "status": status.HTTP_404_NOT_FOUND,
                    "success": False,
                    "message": "Trip not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Only the creator can delete the trip
        if trip.user != request.user:
            return Response(
                {
                    "status": status.HTTP_403_FORBIDDEN,
                    "success": False,
                    "message": "You are not authorized to delete this trip.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        trip.delete()
        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Trip deleted successfully.",
            },
            status=status.HTTP_200_OK,
        )


class TripInterestView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        interests = TripInterest.objects.all()
        serializer = TripInterestSerializer(interests, many=True)
        response = {
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Trip interests retrieved successfully.",
            "data": serializer.data,
        }
        return Response(response, status=status.HTTP_200_OK)


class TripPreferenceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            trip_plan = TripPlan.objects.get(pk=pk)
        except TripPlan.DoesNotExist:
            raise ValidationError("Trip plan not found.")

        # Handle interests field mapping
        data = request.data.copy()
        if "interests" in data:
            data["interest_ids"] = data.pop("interests")

        # Handle preferred_locations field mapping
        if "preferred_locations" in data:
            data["preferred_location_ids"] = data.pop("preferred_locations")

        serializer = TripPreferenceSerializer(
            data=data, context={"request": request, "trip_plan": trip_plan}
        )
        if serializer.is_valid():
            serializer.save(trip_plan=trip_plan)
            return Response(
                {
                    "status": status.HTTP_201_CREATED,
                    "success": True,
                    "message": "Trip preference created successfully.",
                    "data": serializer.data,
                },
                status=status.HTTP_201_CREATED,
            )
        raise ValidationError(serializer.errors)


class GroupOwnerTripPreferenceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, trip_plan_id):
        try:
            # Find the trip plan
            trip_plan = TripPlan.objects.select_related("user").get(pk=trip_plan_id)
        except TripPlan.DoesNotExist:
            return Response(
                {"status": False, "message": "Trip plan not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Find the creator’s preference for this trip
        try:
            trip_preference = TripPreference.objects.get(
                user=trip_plan.user, trip_plan=trip_plan
            )
        except TripPreference.DoesNotExist:
            return Response(
                {"status": False, "message": "Group owner's trip preference not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = TripPreferenceSerializer(trip_preference)
        data = serializer.data
        data["group_creator_id"] = trip_plan.user.id

        return Response(
            {
                "status": True,
                "message": "Group owner's trip preference fetched successfully",
                "data": data,
            },
            status=status.HTTP_200_OK,
        )


class JoinTripView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get("code")
        if not code:
            return Response(
                {
                    "status": status.HTTP_400_BAD_REQUEST,
                    "success": False,
                    "message": "Trip code is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            trip = TripPlan.objects.get(code=code)
        except TripPlan.DoesNotExist:
            return Response(
                {
                    "status": status.HTTP_404_NOT_FOUND,
                    "success": False,
                    "message": "Invalid Code",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if request.user in trip.members.all():
            return Response(
                {
                    "status": status.HTTP_400_BAD_REQUEST,
                    "success": False,
                    "message": "You are already a member of this trip.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        trip.members.add(request.user)
        # Update invitation status if exists
        invitations = TripInvitation.objects.filter(
            trip_plan=trip, invitee=request.user, status="pending"
        )
        if invitations.exists():
            invitations.update(status="accepted", responded_at=timezone.now())

        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Successfully joined the trip.",
                "data": TripDetailSerializer(trip).data,
            },
            status=status.HTTP_200_OK,
        )


class TripDetailsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            trip_plan = TripPlan.objects.get(pk=pk)
        except TripPlan.DoesNotExist:
            raise ValidationError("Trip plan not found.")

        # Check if the user is a member or creator
        if (
            request.user not in trip_plan.members.all()
            and request.user != trip_plan.user
        ):
            raise ValidationError("You are not authorized to view this trip.")

        # Aggregate preferences
        preferences = TripPreference.objects.filter(trip_plan=trip_plan)
        if not preferences.exists():
            return Response(
                {
                    "status": status.HTTP_200_OK,
                    "success": True,
                    "message": "No preferences set yet.",
                    "data": {
                        "trip_name": trip_plan.trip_name,
                        "creator": trip_plan.user.email,
                        "members": [member.email for member in trip_plan.members.all()],
                        "locations": [],
                        "message": "No messages available.",
                        "availability": [],
                    },
                },
                status=status.HTTP_200_OK,
            )

        # Merge locations (remove duplicates)
        all_locations = set()
        for pref in preferences:
            # preferred_locations is now a ManyToManyField, so we need to iterate over the related objects
            for location in pref.preferred_locations.all():
                all_locations.add(location)

        # Serialize the locations
        location_serializer = LocationSerializer(list(all_locations)[:5], many=True)
        locations = location_serializer.data

        # Determine common availability dates
        available_dates = [pref.available_dates for pref in preferences]
        common_dates = (
            set(available_dates[0]).intersection(*available_dates[1:])
            if available_dates
            else set()
        )

        # Prepare members list with delete option (only for creator)
        members = [
            {"username": member.email, "can_delete": request.user == trip_plan.user}
            for member in trip_plan.members.all()
        ]

        response_data = {
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Trip details retrieved successfully.",
            "data": {
                "trip_name": trip_plan.trip_name,
                "creator": trip_plan.user.email,
                "members": members,
                "locations": locations,
                "message": "Messaging feature coming soon!",  # Placeholder
                "availability": sorted(list(common_dates)) if common_dates else [],
            },
        }

        # Add upgrade prompt if more than 5 locations exist
        if len(all_locations) > 5:
            response_data["data"]["upgrade_required"] = True

        return Response(response_data, status=status.HTTP_200_OK)


# Location and Popular Destination Views
class LocationView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        locations = Location.objects.all()
        serializer = LocationSerializer(locations, many=True)
        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Locations retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class PopularDestinationView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        city = request.query_params.get("city", None)
        if not city:
            return Response(
                {
                    "status": status.HTTP_400_BAD_REQUEST,
                    "success": False,
                    "message": "City name is required as a query parameter.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get all matching location(s) with that city name
        locations = Location.objects.filter(city_name__iexact=city)

        if not locations.exists():
            return Response(
                {
                    "status": status.HTTP_404_NOT_FOUND,
                    "success": False,
                    "message": "No locations found for the given city.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Get all popular destinations related to these locations
        popular_destinations = PopularDestination.objects.filter(location__in=locations)
        serializer = PopularDestinationSerializer(popular_destinations, many=True)

        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": f'Popular destinations for city "{city}" retrieved successfully.',
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class TripLocationsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, trip_id):
        user = request.user

        try:
            trip = TripPlan.objects.get(id=trip_id)
        except TripPlan.DoesNotExist:
            return Response(
                {
                    "status": status.HTTP_404_NOT_FOUND,
                    "success": False,
                    "message": "Trip not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if user not in trip.members.all() and user != trip.user:
            return Response(
                {
                    "status": status.HTTP_403_FORBIDDEN,
                    "success": False,
                    "message": "You are not a member of this trip.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # Get TripPreference objects
        preferences = TripPreference.objects.filter(trip_plan=trip).order_by("id")
        serializer = TripPreferenceLocationSerializer(
            preferences, many=True, context={"request": request}
        )

        # Flatten & deduplicate, then sort by location ID
        seen = set()
        unique_locations = []
        for pref in serializer.data:
            for loc in pref["locations"]:
                key = loc["id"]  # Use ID for uniqueness to ensure sequential ordering
                if key not in seen:
                    seen.add(key)
                    unique_locations.append(loc)

        # Sort locations sequentially by ID
        unique_locations.sort(key=lambda x: x["id"])

        message = (
            "Trip Group locations retrieved successfully."
            if unique_locations
            else "No locations found for this trip."
        )

        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": message,
                "data": unique_locations,
            },
            status=status.HTTP_200_OK,
        )


class TripGroupMembersAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, trip_id):
        trip = get_object_or_404(TripPlan, id=trip_id)

        # check permission: only creator or members can view
        if request.user != trip.user and request.user not in trip.members.all():
            return Response(
                {"detail": "You are not allowed to view this trip's members."},
                status=status.HTTP_403_FORBIDDEN,
            )

        members = trip.members.all()
        serializer = TripMemberSerializer(members, many=True)
        response = {
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Trip members retrieved successfully.",
            "data": serializer.data,
        }
        return Response(response, status=status.HTTP_200_OK)


class TripListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        trips = TripPlan.objects.filter(members=user).order_by("-created_at")
        serializer = TripSerializer(trips, many=True, context={"request": request})
        return Response(
            {
                "status": 200,
                "success": True,
                "message": "Trips fetched successfully.",
                "data": serializer.data,
            }
        )


class UpcomingTripsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = now().date()
        user = request.user

        # Fetch all trips where the user is creator or member
        user_trips = TripPlan.objects.filter(
            Q(user=user) | Q(members=user)
        ).prefetch_related("trip_preferences")

        # Filter upcoming trips based on available_dates in TripPreference
        upcoming_trips = []
        for trip in user_trips:
            for pref in trip.trip_preferences.all():
                if pref.available_dates:
                    # Find if any date is in the future
                    if any(d >= str(today) for d in pref.available_dates):
                        upcoming_trips.append(trip)
                        break  # no need to check other prefs for this trip

        # Sort by the earliest available date
        upcoming_trips = sorted(
            upcoming_trips,
            key=lambda t: min(
                d for p in t.trip_preferences.all() for d in (p.available_dates or [])
            ),
        )

        trips_serializer = TripSerializer(
            upcoming_trips, many=True, context={"request": request}
        )

        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Upcoming trips retrieved successfully.",
                "data": trips_serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class HomeAPIView(APIView):
    def get(self, request):
        today = now().date()
        user = request.user

        # Fetch all trips where the user is creator or member
        user_trips = TripPlan.objects.filter(
            Q(user=user) | Q(members=user)
        ).prefetch_related("trip_preferences")

        # Filter upcoming trips based on available_dates in TripPreference
        upcoming_trips = []
        for trip in user_trips:
            for pref in trip.trip_preferences.all():
                if pref.available_dates:
                    # Find if any date is in the future
                    if any(d >= str(today) for d in pref.available_dates):
                        upcoming_trips.append(trip)
                        break  # no need to check other prefs for this trip

        # Sort by the earliest available date
        upcoming_trips = sorted(
            upcoming_trips,
            key=lambda t: min(
                d for p in t.trip_preferences.all() for d in (p.available_dates or [])
            ),
        )

        # Limit to first 2
        upcoming_trips = upcoming_trips[:2]

        trips_serializer = TripSerializer(
            upcoming_trips, many=True, context={"request": request}
        )

        destinations = PopularDestination.objects.all().order_by("?")
        destinations_serializer = PopularDestinationSerializer(
            destinations, many=True, context={"request": request}
        )

        blogs = Blog.objects.all().order_by("-created_at")
        blogs_serializer = BlogSerializer(
            blogs, many=True, context={"request": request}
        )

        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Home data retrieved successfully.",
                "upcoming_trips": trips_serializer.data,
                "popular_destinations": destinations_serializer.data,
                "blogs": blogs_serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class SlideImageListView(APIView):
    def get(self, request):
        slides = SlideImage.objects.all().order_by("-created_at")
        serializer = SlideImageSerializer(
            slides, many=True, context={"request": request}
        )
        return Response(
            {
                "status": 200,
                "success": True,
                "message": "Slide images retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class MyTripView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        my_trip = user.joined_trips.all()

        data = [
            {
                "id": trip.id,
                "trip_name": trip.trip_name,
                "image": trip.image.url if trip.image else None,
                "cteated_at": trip.created_at,
            }
            for trip in my_trip
        ]

        response_data = {
            "code": status.HTTP_200_OK,
            "message": "All of my thip",
            "data": data,
        }
        return Response(response_data, status=status.HTTP_200_OK)


class RemoveTripMemberAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, trip_id, user_id):
        trip = get_object_or_404(TripPlan, id=trip_id)

        # Only trip creator can remove members
        if request.user != trip.user:
            return Response(
                {"detail": "Only the trip creator can remove members."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            member = trip.members.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found in this trip."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Prevent removing the creator themselves
        if member == trip.user:
            return Response(
                {
                    "status": status.HTTP_400_BAD_REQUEST,
                    "success": False,
                    "message": "Creator cannot remove themselves.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        trip.members.remove(member)
        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Member removed successfully.",
            },
            status=status.HTTP_200_OK,
        )


class TripCommonDatesAPIView(APIView):
    def get(self, request, trip_id):
        try:
            trip_plan = TripPlan.objects.get(id=trip_id)
        except TripPlan.DoesNotExist:
            return Response(
                {
                    "status": status.HTTP_404_NOT_FOUND,
                    "success": False,
                    "message": "Trip plan not found",
                    "data": [],
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        preferences = trip_plan.trip_preferences.all()
        if not preferences.exists():
            return Response(
                {
                    "status": status.HTTP_200_OK,
                    "success": True,
                    "message": "No preferences found for this trip",
                    "data": [],
                },
                status=status.HTTP_200_OK,
            )

        # Convert each member's available_dates to a set
        date_sets = [
            set(pref.available_dates) for pref in preferences if pref.available_dates
        ]

        if not date_sets:
            common_dates = []
        else:
            # Intersection of all sets
            common_dates = list(reduce(lambda x, y: x & y, date_sets))
            common_dates.sort()  # Optional: sort dates

        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "Common available dates retrieved successfully",
                "data": common_dates,
            },
            status=status.HTTP_200_OK,
        )


class LocationWithTripLocationAPIView(APIView):
    def get(self, request):
        locations = Location.objects.all()
        serializer = LocationSerializerWithTripLocation(locations, many=True)
        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "trip location retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class TripLocationLikeToggle(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, trip_group_id, location_id):
        user = request.user

        # Check if the user is a member of the trip group
        try:
            trip_group = TripPlan.objects.get(id=trip_group_id)
        except TripPlan.DoesNotExist:
            return Response(
                {
                    "status": 404,
                    "success": False,
                    "message": "Trip group not found.",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check if user is member or creator
        if user not in trip_group.members.all() and user != trip_group.user:
            return Response(
                {
                    "status": 403,
                    "success": False,
                    "message": "You are not a member of this trip group.",
                    "data": None,
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # Check if the location exists
        try:
            location = Location.objects.get(id=location_id)
        except Location.DoesNotExist:
            return Response(
                {
                    "status": status.HTTP_404_NOT_FOUND,
                    "success": False,
                    "message": "Location not found.",
                    "data": None,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check if location belongs to this trip group (via trip preferences)
        location_in_trip = TripPreference.objects.filter(
            trip_plan=trip_group, preferred_locations=location
        ).exists()

        if not location_in_trip:
            return Response(
                {
                    "status": status.HTTP_400_BAD_REQUEST,
                    "success": False,
                    "message": "This location does not belong to the specified trip group. Only locations added to trip preferences can be liked.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get or create TripLocation object
        trip_location, created = TripLocation.objects.get_or_create(
            trip_plan=trip_group, location=location, defaults={"like_count": 0}
        )

        # Toggle like/unlike
        if user in trip_location.liked_users.all():
            trip_location.liked_users.remove(user)
            liked = False
            msg = "Location unliked successfully."
        else:
            trip_location.liked_users.add(user)
            liked = True
            msg = "Location liked successfully."

        # Update like count
        trip_location.like_count = trip_location.liked_users.count()
        trip_location.save()

        serializer = TripLocationLikeSerializer(
            trip_location, context={"request": request}
        )
        return Response(
            {
                "status": status.HTTP_200_OK,
                "success": True,
                "message": msg,
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


PLACEHOLDER_IMG = "https://via.placeholder.com/400x300.png?text=No+Image"
HEADERS = {"User-Agent": "LetsTrip/1.0 (choyon.ugv@gmail.com)"}


# # ==============================
# # Async Wikidata image fetcher
# # ==============================
# async def fetch_wikidata_image_async(client, name):
#     try:
#         url = f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search={quote(name)}&language=en&format=json&type=item"
#         resp = await client.get(url, timeout=10)
#         results = resp.json().get("search", [])
#         if not results:
#             return name, PLACEHOLDER_IMG

#         entity_id = results[0]["id"]
#         entity_url = f"https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"
#         entity_resp = await client.get(entity_url, timeout=10)
#         claims = entity_resp.json()["entities"][entity_id].get("claims", {})
#         if "P18" in claims:
#             file_name = claims["P18"][0]["mainsnak"]["datavalue"]["value"].replace(" ", "_")
#             image = f"https://commons.wikimedia.org/wiki/Special:FilePath/{file_name}?width=500"
#             return name, image
#     except Exception:
#         pass
#     return name, PLACEHOLDER_IMG


# async def fetch_all_images_async(names):
#     async with httpx.AsyncClient(headers=HEADERS) as client:
#         tasks = [fetch_wikidata_image_async(client, n) for n in names]
#         results = await asyncio.gather(*tasks)
#     return dict(results)


# # ==============================
# # Helper: Fetch city info (short)
# # ==============================
# def fetch_city_description_and_image(city_name):
#     try:
#         # Step 1: Search Wikidata
#         search_url = (
#             f"https://www.wikidata.org/w/api.php?"
#             f"action=wbsearchentities&search={quote(city_name)}"
#             f"&language=en&format=json&type=item"
#         )
#         search_resp = requests.get(search_url, headers=HEADERS, timeout=10)
#         results = search_resp.json().get("search", [])
#         if not results:
#             return f"{city_name} is a city.", PLACEHOLDER_IMG

#         entity_id = results[0]["id"]
#         entity_url = f"https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"
#         entity_resp = requests.get(entity_url, headers=HEADERS, timeout=10)
#         entity = entity_resp.json()["entities"][entity_id]
#         claims = entity.get("claims", {})

#         # Step 2: Short fallback
#         description = entity.get("descriptions", {}).get("en", {}).get("value", f"{city_name} is a city.")
#         image = PLACEHOLDER_IMG

#         # Step 3: Try image (P18)
#         if "P18" in claims:
#             try:
#                 file_name = claims["P18"][0]["mainsnak"]["datavalue"]["value"].replace(" ", "_")
#                 image = f"https://commons.wikimedia.org/wiki/Special:FilePath/{file_name}?width=500"
#             except Exception:
#                 pass

#         # Step 4: Try to fetch long Wikipedia extract (100+ words)
#         sitelinks = entity.get("sitelinks", {})
#         enwiki = sitelinks.get("enwiki", {})
#         if enwiki:
#             wiki_title = enwiki.get("title")
#             if wiki_title:
#                 wiki_url = (
#                     f"https://en.wikipedia.org/w/api.php?"
#                     f"action=query&prop=extracts&explaintext&exsectionformat=plain"
#                     f"&format=json&formatversion=2&titles={quote(wiki_title)}"
#                 )
#                 wiki_resp = requests.get(wiki_url, headers=HEADERS, timeout=15)
#                 wiki_data = wiki_resp.json()
#                 pages = wiki_data.get("query", {}).get("pages", [])
#                 for page in pages:
#                     extract = page.get("extract", "").strip()
#                     if len(extract.split()) >= 100:
#                         # Trim to roughly 150–200 words (clean cutoff)
#                         words = extract.split()
#                         description = " ".join(words[:200])
#                         break

#         return description, image
#     except Exception as e:
#         print(f"Fetch failed for {city_name}: {e}")
#         return f"{city_name} is a city.", PLACEHOLDER_IMG


# # ==============================
# # Google Places API
# # ==============================
# def fetch_popular_places_google(lat, lon, radius=5000, limit=10, api_key=None):
#     if not api_key:
#         raise ValueError("Google API key is required")

#     url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
#     params = {
#         "location": f"{lat},{lon}",
#         "radius": radius,
#         "type": "tourist_attraction",
#         "key": api_key,
#     }

#     try:
#         resp = requests.get(url, params=params, timeout=10)
#         results = resp.json().get("results", [])
#         places = []
#         for r in results[:limit]:
#             photo_url = PLACEHOLDER_IMG
#             if "photos" in r:
#                 photo_ref = r["photos"][0]["photo_reference"]
#                 photo_url = (
#                     f"https://maps.googleapis.com/maps/api/place/photo?"
#                     f"maxwidth=500&photoreference={photo_ref}&key={api_key}"
#                 )
#             places.append({"name": r["name"], "image": photo_url})
#         return places
#     except Exception as e:
#         print("Google fetch failed:", e)
#         return []


# # ==============================
# # Main API View
# # ==============================
# class FetchAndSaveCityView(APIView):
#     def post(self, request):
#         city_name = request.data.get("city")
#         if not city_name:
#             return Response({"error": "City name is required"}, status=400)

#         cache_key = f"city_data:{city_name.lower()}"
#         cached = cache.get(cache_key)
#         if cached:
#             return Response(cached, status=200)

#         # Step 1: Nominatim lookup
#         try:
#             nom_url = (
#                 f"https://nominatim.openstreetmap.org/search?"
#                 f"city={quote(city_name)}&format=json&limit=1&addressdetails=1"
#             )
#             r = requests.get(nom_url, headers=HEADERS, timeout=10)
#             r.raise_for_status()
#             data = r.json()
#             if not data:
#                 return Response({"error": "City not found"}, status=404)
#             city_info = data[0]
#         except Exception as e:
#             return Response({"error": f"Nominatim failed: {e}"}, status=500)

#         lat, lon = city_info["lat"], city_info["lon"]
#         country = city_info["address"].get("country", "Unknown")

#         # Step 2: Wikidata basic info
#         description, image = fetch_city_description_and_image(city_name)

#         # Step 3: Save or update
#         location, _ = Location.objects.update_or_create(
#             city_name=city_name,
#             defaults={
#                 "country": country,
#                 "latitude": lat,
#                 "longitude": lon,
#                 "description": description,
#                 "image": image,
#             },
#         )

#         # Step 4: Google Places
#         google_api_key = getattr(settings, "GOOGLE_MAPS_API_KEY", None)
#         places = fetch_popular_places_google(lat, lon, api_key=google_api_key)

#         # (Optional async Wikidata enrichment — only if no photo)
#         names_missing_img = [p["name"] for p in places if PLACEHOLDER_IMG in p["image"]]
#         if names_missing_img:
#             wikidata_map = asyncio.run(fetch_all_images_async(names_missing_img))
#             for p in places:
#                 if p["name"] in wikidata_map and PLACEHOLDER_IMG in p["image"]:
#                     p["image"] = wikidata_map[p["name"]]

#         # Step 5: Save popular places
#         for p in places:
#             PopularDestination.objects.update_or_create(
#                 location=location,
#                 name=p["name"],
#                 defaults={"image": p["image"], "description": ""},
#             )

#         response_data = {
#             "message": "City data fetched successfully",
#             "city": {
#                 "city_name": location.city_name,
#                 "country": location.country,
#                 "latitude": location.latitude,
#                 "longitude": location.longitude,
#                 "description": location.description,
#                 "image": location.image,
#                 "popular_destinations": places,
#             },
#         }

#         # Cache for next time (1 day)
#         cache.set(cache_key, response_data, timeout=86400)

#         return Response(response_data, status=201)


# ======================================
# 🔹 Async Fetch Helpers
# ======================================
async def fetch_nominatim_async(client, city_name):
    try:
        url = f"https://nominatim.openstreetmap.org/search?city={quote(city_name)}&format=json&limit=1&addressdetails=1"
        r = await client.get(url, timeout=6)
        data = r.json()
        if not data:
            return None
        city = data[0]
        return {
            "lat": city["lat"],
            "lon": city["lon"],
            "country": city["address"].get("country", "Unknown"),
        }
    except Exception as e:
        print("Nominatim failed:", e)
        return None


async def fetch_wikidata_async(client, city_name):
    try:
        # Search Wikidata
        url = f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search={quote(city_name)}&language=en&format=json&type=item"
        r = await client.get(url, timeout=6)
        results = r.json().get("search", [])
        if not results:
            return f"{city_name} is a city.", PLACEHOLDER_IMG

        entity_id = results[0]["id"]
        entity_url = f"https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"
        e = await client.get(entity_url, timeout=6)
        entity = e.json()["entities"][entity_id]
        claims = entity.get("claims", {})

        description = entity.get("descriptions", {}).get("en", {}).get("value", f"{city_name} is a city.")
        image = PLACEHOLDER_IMG
        if "P18" in claims:
            file_name = claims["P18"][0]["mainsnak"]["datavalue"]["value"].replace(" ", "_")
            image = f"https://commons.wikimedia.org/wiki/Special:FilePath/{file_name}?width=500"

        # Wikipedia extract (short)
        sitelinks = entity.get("sitelinks", {})
        enwiki = sitelinks.get("enwiki", {}).get("title")
        if enwiki:
            wiki_url = (
                f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts"
                f"&explaintext&exsectionformat=plain&format=json&formatversion=2"
                f"&titles={quote(enwiki)}"
            )
            w = await client.get(wiki_url, timeout=8)
            pages = w.json().get("query", {}).get("pages", [])
            for p in pages:
                extract = p.get("extract", "").strip()
                if len(extract.split()) >= 100:
                    description = " ".join(extract.split()[:200])
                    break
        return description, image
    except Exception as e:
        print("Wikidata failed:", e)
        return f"{city_name} is a city.", PLACEHOLDER_IMG


async def fetch_google_places_async(client, lat, lon, api_key):
    try:
        url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            "location": f"{lat},{lon}",
            "radius": 5000,
            "type": "tourist_attraction",
            "key": api_key,
        }
        r = await client.get(url, params=params, timeout=8)
        results = r.json().get("results", [])
        places = []
        for p in results[:10]:
            img = PLACEHOLDER_IMG
            if "photos" in p:
                ref = p["photos"][0]["photo_reference"]
                img = f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=500&photoreference={ref}&key={api_key}"
            places.append({"name": p["name"], "image": img})
        return places
    except Exception as e:
        print("Google fetch failed:", e)
        return []


async def fetch_wikidata_image_async(client, name):
    try:
        url = f"https://www.wikidata.org/w/api.php?action=wbsearchentities&search={quote(name)}&language=en&format=json&type=item"
        r = await client.get(url, timeout=5)
        results = r.json().get("search", [])
        if not results:
            return name, PLACEHOLDER_IMG
        entity_id = results[0]["id"]
        entity_url = f"https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"
        e = await client.get(entity_url, timeout=5)
        claims = e.json()["entities"][entity_id].get("claims", {})
        if "P18" in claims:
            file_name = claims["P18"][0]["mainsnak"]["datavalue"]["value"].replace(" ", "_")
            image = f"https://commons.wikimedia.org/wiki/Special:FilePath/{file_name}?width=500"
            return name, image
    except Exception:
        pass
    return name, PLACEHOLDER_IMG


async def fetch_all_images_async(names):
    async with httpx.AsyncClient(headers=HEADERS) as client:
        tasks = [fetch_wikidata_image_async(client, n) for n in names]
        results = await asyncio.gather(*tasks, return_exceptions=True)
    return dict(r for r in results if isinstance(r, tuple))


# ======================================
# 🔹 Main Async View
# ======================================
class FetchAndSaveCityView(APIView):
    def post(self, request):
        city_name = request.data.get("city")
        if not city_name:
            return Response({"error": "City name is required"}, status=400)

        cache_key = f"city_data:{city_name.lower()}"
        if cached := cache.get(cache_key):
            return Response(cached, status=200)

        google_api_key = getattr(settings, "GOOGLE_MAPS_API_KEY", None)

        async def gather_all():
            async with httpx.AsyncClient(headers=HEADERS) as client:
                # Run all core fetchers in parallel
                nom_task = fetch_nominatim_async(client, city_name)
                wiki_task = fetch_wikidata_async(client, city_name)
                # Wait for Nominatim first (we need lat/lon before Google)
                nom_result = await nom_task
                if not nom_result:
                    return None
                lat, lon = nom_result["lat"], nom_result["lon"]
                google_task = fetch_google_places_async(client, lat, lon, google_api_key)
                desc_img, places = await asyncio.gather(wiki_task, google_task)
                return nom_result, desc_img, places

        try:
            nom_result, (description, image), places = asyncio.run(gather_all())
        except Exception as e:
            return Response({"error": f"Fetch failed: {e}"}, status=500)

        if not nom_result:
            return Response({"error": "City not found"}, status=404)

        lat, lon, country = nom_result["lat"], nom_result["lon"], nom_result["country"]

        # Missing images — patch in parallel
        missing = [p["name"] for p in places if PLACEHOLDER_IMG in p["image"]]
        if missing:
            wikidata_imgs = asyncio.run(fetch_all_images_async(missing))
            for p in places:
                if PLACEHOLDER_IMG in p["image"]:
                    p["image"] = wikidata_imgs.get(p["name"], p["image"])

        # Save DB objects
        location, _ = Location.objects.update_or_create(
            city_name=city_name,
            defaults={
                "country": country,
                "latitude": lat,
                "longitude": lon,
                "description": description,
                "image": image,
            },
        )
        PopularDestination.objects.bulk_create(
            [
                PopularDestination(location=location, name=p["name"], image=p["image"], description="")
                for p in places
            ],
            ignore_conflicts=True,
        )

        data = {
            "message": "City data fetched successfully",
            "city": {
                "city_name": location.city_name,
                "country": location.country,
                "latitude": location.latitude,
                "longitude": location.longitude,
                "description": location.description,
                "image": location.image,
                "popular_destinations": places,
            },
        }

        cache.set(cache_key, data, 86400)
        return Response(data, status=201)