from . import models
from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import User, PasswordResetOTP
from django.contrib.auth.password_validation import validate_password


class SignupSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.User
        fields = ['first_name', 'last_name', 'email', 'phone', 'location', 'password']
        extra_kwargs = {
            'first_name': {'required': True, 'allow_blank': False},
            'last_name': {'required': True, 'allow_blank': False},
            'email': {'required': True, 'allow_blank': False},
            'password': {'write_only': True, 'min_length': 8, 'required': True},
        }

    def create(self, validated_data):
        user = models.User.objects.create_user(
            **validated_data,
        )
        return user


class SigninSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        data['email'] = data['email'].lower()  # Normalize email
        return data

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.User
        fields = ['id', 'first_name', 'last_name', 'email', 'phone', 'avatar', 'location']


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)


class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)  # Require OTP code
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email').lower()  # Normalize email
        code = data.get('code')
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')

        if new_password != confirm_password:
            raise serializers.ValidationError("Passwords do not match.")

        # Validate password strength
        try:
            validate_password(new_password)
        except serializers.ValidationError as e:
            raise serializers.ValidationError({"new_password": str(e)})

        # Check if user exists
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User with this email does not exist.")

        # Check for valid, verified, unused OTP
        try:
            otp = PasswordResetOTP.objects.get(
                user=user,
                code=code,
                is_used=False,
                is_verified=True,
                created_at__gte=timezone.now() - timedelta(minutes=2)
            )
        except PasswordResetOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid or expired OTP.")

        # Save user and otp for use in view
        self.user = user
        self.otp = otp

        return data