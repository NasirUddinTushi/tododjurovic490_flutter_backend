from rest_framework import serializers
from .models import (
    GroupMessage,
    Poll,
    PollOption,
    Vote,
)
from apps.trips.models import TripPlan
from apps.account.models import User


class GroupMessageSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = GroupMessage
        fields = (
            "id",
            "group",
            "user",
            "text",
            "timestamp",
        )

class PollOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PollOption
        fields = ('id', 'text')


class PollSerializer(serializers.ModelSerializer):
    # votes_count = serializers.IntegerField()
    options = PollOptionSerializer(many=True, read_only=True)
    class Meta:
        model = Poll
        fields = ('id', 'group', 'question', 'created_by', 'options')
        depth = 1


class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ('option','user')
