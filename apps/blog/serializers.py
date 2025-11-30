from rest_framework import serializers
from .models import Blog
from apps.account.serializers import UserSerializer


class BlogSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Blog
        fields = ['id', 'full_name', 'title', 'content', 'image', 'created_at']

    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip()
