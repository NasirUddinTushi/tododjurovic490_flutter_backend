from django.urls import path
from .views import (
    TripPlanView,
    TripPreferenceView,
    JoinTripView,
    PopularDestinationView,
    LocationView,
    TripDetailsView,
    TripListView,
    TripInterestView,
    SlideImageListView,
    MyTripView,
    HomeAPIView,
    UpcomingTripsView,
    TripLocationsAPIView,
    TripGroupMembersAPIView,
    RemoveTripMemberAPIView,
    TripCommonDatesAPIView,
    LocationWithTripLocationAPIView,
    TripLocationLikeToggle,
    GroupOwnerTripPreferenceView,
    FetchAndSaveCityView,
)

urlpatterns = [
    path("trips/", TripPlanView.as_view(), name="trip-plan"),
    path('trips/<int:trip_id>/delete/', TripPlanView.as_view(), name='trip-delete'),
    path("trips/<int:pk>/preferences/", TripPreferenceView.as_view(), name="trip-preference",),
    path("trip-interests/", TripInterestView.as_view(), name="trip-interests"),
    path("trips/join/", JoinTripView.as_view(), name="join-trip"),
    path("trips/<int:pk>/details/", TripDetailsView.as_view(), name="trip-details"),
    path("locations/", LocationView.as_view(), name="location-list"),
    path("popular-destinations/", PopularDestinationView.as_view(), name="popular-destinations-by-city",),
    path("all-trips/", TripListView.as_view(), name="trip-list"),
    path('trip/<int:trip_id>/locations/', TripLocationsAPIView.as_view(), name='trip-locations'),
    path("trip/<int:trip_id>/members/", TripGroupMembersAPIView.as_view(), name="trip-members"),
    path("trips/<int:trip_id>/members/<int:user_id>/delete/", RemoveTripMemberAPIView.as_view(), name="remove-trip-member"),
    path('trips/<int:trip_id>/common-dates/', TripCommonDatesAPIView.as_view(), name='trip-common-dates'),
    path("slide-images/", SlideImageListView.as_view(), name="slide-images"),
    path("home/", HomeAPIView.as_view(), name="home"),
    path("upcoming-trips/", UpcomingTripsView.as_view(), name="upcoming-trips"),
    path("location-with-trip-location/", LocationWithTripLocationAPIView.as_view(), name="location-with-trip-location"),
    path(
        'trip-group/<int:trip_group_id>/location/<int:location_id>/like-toggle/',
        TripLocationLikeToggle.as_view(),
        name='trip-location-like-toggle'
    ),
    path(
        'trip-preferences/group-owner/<int:trip_plan_id>/',
        GroupOwnerTripPreferenceView.as_view(),
        name='group-owner-trip-preference'
    ),

    path('fetch-city/', FetchAndSaveCityView.as_view(), name='fetch-city'),

    # badsha
    path("trips/my/", MyTripView.as_view()),
]
