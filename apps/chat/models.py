from django.db import models
from django.contrib.auth import get_user_model

# Create your models here.
from apps.trips.models import TripPlan

User = get_user_model()

class GroupMessage(models.Model):
    group = models.ForeignKey(TripPlan, on_delete=models.CASCADE, related_name="messages")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}: {self.text}"


class Poll(models.Model):
    group = models.ForeignKey(TripPlan, on_delete=models.CASCADE, related_name="polls")
    question = models.CharField(max_length=255)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.question}"


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options")
    text = models.CharField(max_length=255)

    def vote_count(self):
        return self.votes.count()

    def __str__(self):
        return f"{self.text}"


class Vote(models.Model):
    option = models.ForeignKey(PollOption, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}: {self.option.text}"

