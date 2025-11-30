from django.urls import path
from .views import (
    SignupView,
    SigninView,
    SignoutView,
    PasswordResetRequestView,
    OTPVerification,
    ResendOTPView,
    PasswordResetConfirmView,
    DeleteAccountView,
)

urlpatterns = [
    path('signup/', SignupView.as_view(), name='signup'),
    path('signin/', SigninView.as_view(), name='token_obtain_pair'),
    path('signout/', SignoutView.as_view(), name='signout'),
    path('delete/', DeleteAccountView.as_view(), name='soft-delete-account'),
    path('password-reset/request/', PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password-reset/otp/', OTPVerification.as_view(), name='otp_verification'),
    path('password-reset/resend-otp/', ResendOTPView.as_view(), name='resend_otp'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    # path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
