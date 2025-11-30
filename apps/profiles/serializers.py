from rest_framework import serializers
from apps.account.models import User
from .models import PrivacyPolicy, TermsAndConditions, FAQ


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'first_name',
            'last_name',
            'avatar',
            'email',
            'location',
        )
        read_only_fields = ('email',)


class ProfileImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('avatar',)


class PrivacyPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = PrivacyPolicy
        fields = '__all__'


class TermsAndConditionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TermsAndConditions
        fields = '__all__'


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer']
