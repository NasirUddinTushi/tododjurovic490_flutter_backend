from django.urls import path
from .views import ProfileView, PrivacyPolicyView, TermsAndConditionsView, FAQView, ProfileImageUpdateView

urlpatterns = [
    path('profile/', ProfileView.as_view(), name='user-profile'),
    path('profile/image/update/', ProfileImageUpdateView.as_view(), name='profile-image-update'),
    path('profile/privacy-policy/', PrivacyPolicyView.as_view(), name='privacy-policy'),
    path('profile/terms-and-conditions/', TermsAndConditionsView.as_view(), name='terms-and-conditions'),
    path('profile/faqs/', FAQView.as_view(), name='faqs-list'),
]
