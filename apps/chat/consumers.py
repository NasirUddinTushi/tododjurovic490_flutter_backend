import json

from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model
from channels.db import database_sync_to_async

from .models import GroupMessage, Poll, PollOption, Vote
from .serializers import GroupMessageSerializer, PollSerializer, VoteSerializer
from apps.trips.models import TripPlan
User = get_user_model()


class GroupChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_code = self.scope["url_route"]["kwargs"]["group_code"]
        self.group_name = f"chat_{self.group_code}"

        user = self.scope["user"]

        # JOIN IN GROUP
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        # LEAVE GROUP
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        event = data.get("type")

        if event == "message":
            payload = await self.save_message_and_serialize(data)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "chat.message",
                    "message": payload,
                }
            )
        elif event == "create_poll":
            payload = await self.create_poll_and_serialize(data)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "chat.poll",
                    "poll": payload,
                }
            )
        elif event == "vote":
            payload = await self.register_vote_and_serialize(data)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "chat.poll",
                    "poll": payload,
                }
            )

    # type
    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    async def chat_poll(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def save_message_and_serialize(self, data):
        group = TripPlan.objects.get(code=self.group_code)
        user = self.scope["user"]
        message = GroupMessage(group=group, user=user, text=data["text"])
        message.save()
        return GroupMessageSerializer(message).data

    @database_sync_to_async
    def create_poll_and_serialize(self, data):
        group = TripPlan.objects.get(code=self.group_code)
        user = self.scope["user"]
        poll = Poll(group=group, question=data["question"], created_by=user)
        poll.save()
        for option in data["options"]:
            poll_option = PollOption(poll=poll, text=option)
            poll_option.save()
        return PollSerializer(poll).data

    @database_sync_to_async
    def register_vote_and_serialize(self, data):
        option = PollOption.objects.get(id=data["option_id"])
        user = self.scope["user"]
        vote = Vote(option=option, user=user)
        vote.save()

        # Get the updated poll with all options and votes
        poll = Poll.objects.prefetch_related('options').get(id=data['poll_id'])
        return PollSerializer(poll).data


################# EXAMPLE PAYLODS #################
# {"type": "message", "text": "Hey everyone, let's plan the trip itinerary!"}

# {
#     "type": "create_poll",
#     "question": "Where should we go for dinner?",
#     "options": ["Italian Restaurant", "Sushi Bar", "Mexican Grill"],
# }


# {"type": "vote", "poll_id": 1, "option_id": 3}
################# EXAMPLE PAYLODS #################
