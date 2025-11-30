from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.validators import ValidationError
from django.db import transaction
from rest_framework_simplejwt.views import TokenViewBase
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


from .serializers import (
    SignupSerializer,
    SigninSerializer,
    PasswordResetRequestSerializer,
    PasswordResetVerifySerializer,
    PasswordResetConfirmSerializer,
)
from .models import (
    User,
    PasswordResetOTP,
)
import random
import logging
from django.utils import timezone
from datetime import timedelta
from .utils import send_async_email
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

logger = logging.getLogger(__name__)


class SignupView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "code": status.HTTP_201_CREATED,
                "status": "success",
                "message": "User created successfully",
                "data": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "email": user.email,
                    "loaction": user.location
                }
            }, status=status.HTTP_201_CREATED)

        else:
            raise ValidationError(serializer.errors)


class CustomTokenObtainPairView(TokenViewBase):
    """
    Custom JWT login view with custom response format.
    """
    serializer_class = TokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            tokens = serializer.validated_data
            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'Login successful.',
                'data': tokens
            }, status=status.HTTP_200_OK)

        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            'success': False,
            'message': 'Invalid input.',
            'data': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


token_obtain_pair = CustomTokenObtainPairView.as_view()


class SigninView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = SigninSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            user = authenticate(request, email=email, password=password)

            if user is not None:
                refresh = RefreshToken.for_user(user)
                response_data = {
                    "status": status.HTTP_200_OK,
                    "success": True,
                    "message": "Login successful",
                    "data": {
                        "user_id": user.id,
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "email": user.email,
                        "location": user.location,
                        "access": str(refresh.access_token),
                    },
                }
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                return Response({
                    "success": False,
                    "message": "Invalid credentials",
                    "status": status.HTTP_401_UNAUTHORIZED
                }, status=status.HTTP_401_UNAUTHORIZED)
        return Response({
            "success": False,
            "message": "Login failed",
            "data": serializer.errors,
            "status": status.HTTP_400_BAD_REQUEST
        }, status=status.HTTP_400_BAD_REQUEST)

        # raise ValidationError(serializer.errors)


class SignoutView(APIView):
    def post(self, request):
        return Response({
            "code": status.HTTP_200_OK,
            "status": "success",
            "message": "User signed out successfully"
        }, status=status.HTTP_200_OK)


# Password Reset Request
class PasswordResetRequestView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data['email'].lower()

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({
                    'status': status.HTTP_404_NOT_FOUND,
                    'success': False,
                    'message': 'User with this email does not exist.'
                }, status=status.HTTP_404_NOT_FOUND)

            # Throttle check (1 minute)
            last_otp = PasswordResetOTP.objects.filter(user=user).order_by('-created_at').first()
            if last_otp and (timezone.now() - last_otp.created_at).total_seconds() < 60:
                logger.info(f"OTP throttle triggered for user {user.email}")
                return Response({
                    'status': status.HTTP_429_TOO_MANY_REQUESTS,
                    'success': False,
                    'message': 'Please wait a minute before requesting a new OTP.'
                }, status=status.HTTP_429_TOO_MANY_REQUESTS)

            # Generate 6-digit OTP
            code = f"{random.randint(100000, 999999)}"
            logger.debug(f"Generated OTP for {email}")  # Do not log actual OTP

            # Invalidate all previous unused OTPs
            PasswordResetOTP.objects.filter(user=user, is_used=False).update(is_used=True)

            # Set expiry time (e.g., 5 minutes from now)
            expires_at = timezone.now() + timezone.timedelta(minutes=2)

            # Save new OTP
            PasswordResetOTP.objects.create(user=user, code=code, expires_at=expires_at)

            # Send email
            message = f""" Hello {user.get_full_name()},
            Here is your OTP to reset your password: {code}
            This OTP is valid for 2 minutes. Do not share it with anyone.
            Thanks,
            Your Support Team
            """
            send_async_email(
                subject="Your Password Reset OTP",
                message=message.strip(),
                from_email="noreply@example.com",
                recipient_list=[email]
            )

            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'OTP sent to your email successfully.'
            }, status=status.HTTP_200_OK)

        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            'success': False,
            'message': 'Invalid input.',
            'data': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# OTP Verification
class OTPVerification(APIView):
    permission_classes = []

    def post(self, request):
        serializer = PasswordResetVerifySerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email'].lower()
            code = serializer.validated_data['code']

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({
                    'status': status.HTTP_404_NOT_FOUND,
                    'success': False,
                    'message': 'User with this email does not exist.'
                }, status=status.HTTP_404_NOT_FOUND)

            try:
                otp_obj = PasswordResetOTP.objects.get(user=user, code=code, is_used=False)
            except PasswordResetOTP.DoesNotExist:
                return Response({
                    'status': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'message': 'Invalid or already used OTP.'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Expiration check
            if (timezone.now() - otp_obj.created_at).total_seconds() > 600:
                otp_obj.is_used = True
                otp_obj.save()
                return Response({
                    'status': status.HTTP_400_BAD_REQUEST,
                    'success': False,
                    'message': 'OTP has expired.'
                }, status=status.HTTP_400_BAD_REQUEST)

            # ✅ Mark as verified
            otp_obj.is_verified = True
            otp_obj.save()

            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'OTP is valid and verified.',
                'data': {'email': email}
            }, status=status.HTTP_200_OK)

        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            'success': False,
            'message': 'Invalid data.',
            'data': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# Resend OTP
class ResendOTPView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email'].lower()

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return Response({
                    'status': status.HTTP_404_NOT_FOUND,
                    'success': False,
                    'message': 'User with this email does not exist.'
                }, status=status.HTTP_404_NOT_FOUND)

            # Throttle check
            last_otp = PasswordResetOTP.objects.filter(user=user).order_by('-created_at').first()
            if last_otp and (timezone.now() - last_otp.created_at).total_seconds() < 60:
                return Response({
                    'status': status.HTTP_429_TOO_MANY_REQUESTS,
                    'success': False,
                    'message': 'Please wait a minute before requesting a new OTP.'
                }, status=status.HTTP_429_TOO_MANY_REQUESTS)

            code = f"{random.randint(100000, 999999)}"
            logger.debug(f"Resent OTP for {email}: {code}")

            expires_at = timezone.now() + timedelta(minutes=2)

            PasswordResetOTP.objects.filter(user=user, is_used=False).update(is_used=True)
            PasswordResetOTP.objects.create(user=user, code=code, expires_at=expires_at)

            send_async_email(
                subject="Your Password Reset OTP (Resent)",
                message=f"Use this code to reset your password: {code}",
                from_email="noreply@example.com",
                recipient_list=[email]
            )

            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'A new OTP has been sent to your email.'
            }, status=status.HTTP_200_OK)

        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            'success': False,
            'message': 'Invalid email format.',
            'data': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# Confirm New Password
class PasswordResetConfirmView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.user
            new_password = serializer.validated_data['new_password']
            otp = serializer.otp
            logger.debug(f"Resetting password for {user.email} with new_password: {new_password}")
            with transaction.atomic():
                user.set_password(new_password)
                user.save()
                logger.info(f"Password reset for {user.email}")
                # Verify password immediately after saving
                if user.check_password(new_password):
                    logger.info(f"Password verified for {user.email}")
                else:
                    logger.error(f"Password set failed for {user.email}")
                    return Response({
                        'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                        'success': False,
                        'message': 'Failed to set new password.'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                otp.is_used = True
                otp.is_verified = False
                otp.save()
                PasswordResetOTP.objects.filter(
                    user=user,
                    is_used=False
                ).update(is_used=True, is_verified=False)
            return Response({
                'status': status.HTTP_200_OK,
                'success': True,
                'message': 'Password reset successfully.'
            }, status=status.HTTP_200_OK)
        logger.error(f"Password reset failed: {serializer.errors}")
        return Response({
            'status': status.HTTP_400_BAD_REQUEST,
            'success': False,
            'message': 'Invalid data.',
            'data': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


#  delete account view
class DeleteAccountView(APIView):
    def delete(self, request):
        user = request.user
        user.delete()  # 🔥 permanently remove from DB
        return Response({
            'status': status.HTTP_200_OK,
            'success': True,
            'message': 'Account permanently deleted successfully'
        }, status=status.HTTP_200_OK)
