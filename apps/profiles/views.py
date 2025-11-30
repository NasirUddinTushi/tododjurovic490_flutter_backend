from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
from apps.profiles.serializers import ProfileSerializer
from .serializers import PrivacyPolicySerializer, TermsAndConditionsSerializer, FAQSerializer, ProfileImageSerializer
from .models import PrivacyPolicy, TermsAndConditions, FAQ
# from apps.account.models import User


# Profile View
class ProfileView(APIView):
    def get(self, request):
        user = request.user
        serializer = ProfileSerializer(user)
        response = {
            'status': status.HTTP_200_OK,
            'success': True,
            'message': 'Profile retrieved successfully',
            'data': serializer.data
        }
        return Response(response, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        serializer = ProfileSerializer(user, data=request.data, partial=True)
        print(serializer)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'Profile updated successfully',
                'data': serializer.data
            })
        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            'success': False,
            'message': 'Profile update failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# Profile Image Update View
class ProfileImageUpdateView(APIView):
    def put(self, request):
        user = request.user
        serialier = ProfileImageSerializer(user, data=request.data, partial=True)
        if serialier.is_valid():
            serialier.save()
            response = {
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'Profile image updated successfully',
                'data': serialier.data
            }
            return Response(response, status=status.HTTP_200_OK)


# Privacy Policy View
class PrivacyPolicyView(APIView):
    def get(self, request):
        try:
            policy = PrivacyPolicy.objects.latest('updated_at')
            serializer = PrivacyPolicySerializer(policy)
            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'Privacy Policy fetched successfully',
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        except PrivacyPolicy.DoesNotExist:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'success': False,
                'message': 'Privacy Policy not found'
            }, status=status.HTTP_404_NOT_FOUND)


# Terms and Conditions View
class TermsAndConditionsView(APIView):
    def get(self, request):
        try:
            terms = TermsAndConditions.objects.latest('updated_at')
            serializer = TermsAndConditionsSerializer(terms)
            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'Terms and Conditions fetched successfully',
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        except TermsAndConditions.DoesNotExist:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'success': False,
                'message': 'Terms and Conditions not found'
            }, status=status.HTTP_404_NOT_FOUND)


# FAQ View
class FAQView(APIView):
    def get(self, rewuest):
        faqs = FAQ.objects.all()
        serializer = FAQSerializer(faqs, many=True)
        return Response({
            'status': status.HTTP_200_OK,
            'success': True,
            'message': 'FAQs fetched successfully',
            'data': serializer.data
        }, status=status.HTTP_200_OK)
