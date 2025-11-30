import json
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from .models import Blog
from .serializers import BlogSerializer
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from apps.account.models import User
from apps.trips.models import (
    TripPlan, TripInterest, Location, TripPreference, TripInvitation,
    PopularDestination, TripLocation, SlideImage
)
from apps.profiles.models import PrivacyPolicy, TermsAndConditions, FAQ
from datetime import timedelta
from django.utils import timezone


class BlogView(APIView):
    def get(self, request):
        blogs = Blog.objects.all()
        serializer = BlogSerializer(blogs, many=True)
        response = {
            'status': status.HTTP_200_OK,
            'success': True,
            'message': 'Blog list fetched successfully',
            'data': serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)


class BlogDetailView(APIView):
    def get(self, request, pk):
        try:
            blog = Blog.objects.get(pk=pk)
        except Blog.DoesNotExist:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'success': False,
                'message': 'Blog not found',
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = BlogSerializer(blog)
        response = {
            'status': status.HTTP_200_OK,
            'success': True,
            'message': 'Blog detail fetched successfully',
            'data': serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)


def dashboard_callback(request, context=None):
    if context is None:
        context = {}

    now = timezone.now()

    # Counts
    total_users = User.objects.filter(is_active=True).count()
    total_blogs = Blog.objects.count()
    pending_invitations = TripInvitation.objects.filter(status='pending').count()
    total_trips = TripPlan.objects.count()
    active_locations = Location.objects.count()
    active_slides = SlideImage.objects.filter(is_show=True).count()

    # Recent items
    recent_blogs = Blog.objects.order_by('-created_at')[:5]
    recent_trips = TripPlan.objects.order_by('-created_at')[:5]

    # Chart data for user growth (last 30 days)
    user_growth_data = []
    dates = [(now - timedelta(days=x)).date() for x in range(30, -1, -1)]
    for date in dates:
        count = User.objects.filter(date_joined__date__lte=date).count()
        user_growth_data.append({"x": str(date), "y": count})

    # Inject into context
    context.update({
        "total_users": total_users,
        "total_blogs": total_blogs,
        "pending_invitations": pending_invitations,
        "total_trips": total_trips,
        "active_locations": active_locations,
        "active_slides": active_slides,
        "recent_blogs": recent_blogs,
        "recent_trips": recent_trips,
        "user_growth_data_json": json.dumps(user_growth_data),
    })

    return context
