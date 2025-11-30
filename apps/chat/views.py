from django.shortcuts import render
from django.contrib.auth import get_user_model
from itertools import chain

from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import GroupMessage, Poll, PollOption, Vote
from .serializers import GroupMessageSerializer, PollSerializer, VoteSerializer
from apps.trips.models import TripPlan
User = get_user_model()


class GroupChatHistoryAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, group_id):
        # Get group messages
        messages = GroupMessage.objects.filter(group_id=group_id).select_related("user")
        messages_data = [
            {
                "type": "message",
                "id": m.id,
                "user": f"{m.user.first_name} {m.user.last_name}",
                "text": m.text,
                "timestamp": m.timestamp,
            }
            for m in messages
        ]

        # Get polls
        polls = Poll.objects.filter(group_id=group_id).select_related("created_by")
        polls_data = [
            {
                "type": "poll",
                "id": p.id,
                "user": f"{p.created_by.first_name} {p.created_by.last_name}",
                "question": p.question,
                "options": [
                    {"id": o.id, "text": o.text, "votes": o.vote_count()}
                    for o in p.options.all()
                ],
                "timestamp": p.created_at,
            }
            for p in polls
        ]

        # Get votes
        votes = Vote.objects.filter(option__poll__group_id=group_id).select_related(
            "user", "option", "option__poll"
        )
        votes_data = [
            {
                "type": "vote",
                "id": v.id,
                "user": f"{v.user.first_name} {v.user.last_name}",
                "poll_id": v.option.poll.id,
                "option_text": v.option.text,
                "timestamp": v.created_at,
            }
            for v in votes
        ]

        # Merge all events
        all_events = list(chain(messages_data, polls_data, votes_data))

        # Sort by timestamp
        all_events_sorted = sorted(all_events, key=lambda x: x["timestamp"])
        response_data = {
            "code": status.HTTP_200_OK,
            "success": True,
            "message": "Retrieved chat history",
            "data": all_events_sorted,
        }
        return Response(response_data, status=status.HTTP_200_OK)
