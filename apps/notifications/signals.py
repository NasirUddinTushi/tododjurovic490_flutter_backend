from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import Notification
from .utils import notify_users
from apps.trips.models import TripPlan, TripInvitation, TripLocation
from apps.blog.models import Blog
from apps.account.models import PasswordResetOTP
from apps.chat.models import GroupMessage, Poll, Vote

User = get_user_model()


@receiver(post_save, sender=User)
def user_created_notification(sender, instance, created, **kwargs):

    if created:
        # Push notification
        notify_users(
            [instance],   #
            "Welcome!",
            "Your profile has been created.",
            {"type": "profile_created"}
        )


@receiver(post_save, sender=User)
def user_updated_notification(sender, instance, created, **kwargs):

    if not created:
        notify_users(
            [instance],
            "Profile Updated",
            "Your profile has been updated.",
            {"type": "profile_updated"},
        )


@receiver(post_save, sender=TripPlan)
def trip_created_notification(sender, instance, created, **kwargs):
    if created:
        notify_users(
            [instance.user],
            "Trip Created",
            f"Your trip '{instance.trip_name}' has been created successfully.",
            {"type": "trip_created", "trip_id": instance.id}
        )


@receiver(m2m_changed, sender=TripPlan.members.through)
def trip_member_added_notification(sender, instance, action, pk_set, **kwargs):
    if action == "post_add":
        for user_id in pk_set:
            if user_id != instance.user.id:  # not the creator
                user = User.objects.get(id=user_id)
                notify_users(
                    [user],
                    "Added to Trip",
                    f"You have been added to the trip '{instance.trip_name}'",
                    {"type": "added_to_trip", "trip_id": instance.id}
                )


@receiver(post_save, sender=TripInvitation)
def trip_invitation_notification(sender, instance, created, **kwargs):
    if created:
        notify_users(
            [instance.invitee],
            "Trip Invitation",
            f"You have been invited to join '{instance.trip_plan.trip_name}' by {instance.inviter.get_full_name()}",
            {"type": "trip_invitation", "trip_id": instance.trip_plan.id}
        )
    else:
        if instance.status == "accepted":
            notify_users(
                [instance.inviter],
                "Invitation Accepted",
                f"{instance.invitee.get_full_name()} has accepted your invitation to '{instance.trip_plan.trip_name}'",
                {"type": "invitation_accepted", "trip_id": instance.trip_plan.id}
            )
        elif instance.status == "declined":
            notify_users(
                [instance.inviter],
                "Invitation Declined",
                f"{instance.invitee.get_full_name()} has declined your invitation to '{instance.trip_plan.trip_name}'",
                {"type": "invitation_declined", "trip_id": instance.trip_plan.id}
            )


@receiver(post_save, sender=GroupMessage)
def group_message_notification(sender, instance, created, **kwargs):
    if created:
        members = instance.group.members.exclude(id=instance.user.id)
        if members.exists():
            notify_users(
                members,
                f"New message in {instance.group.trip_name}",
                f"{instance.user.get_full_name()}: {instance.text[:50]}{'...' if len(instance.text) > 50 else ''}",
                {"type": "group_message", "trip_id": instance.group.id, "message_id": instance.id}
            )


@receiver(post_save, sender=Poll)
def poll_created_notification(sender, instance, created, **kwargs):
    if created:
        members = instance.group.members.exclude(id=instance.created_by.id)
        if members.exists():
            notify_users(
                members,
                f"New poll in {instance.group.trip_name}",
                f"{instance.created_by.get_full_name()} created a poll: {instance.question}",
                {"type": "new_poll", "trip_id": instance.group.id, "poll_id": instance.id}
            )


@receiver(post_save, sender=Vote)
def vote_notification(sender, instance, created, **kwargs):
    if created:
        notify_users(
            [instance.option.poll.created_by],
            f"New vote on your poll",
            f"{instance.user.get_full_name()} voted on '{instance.option.poll.question}'",
            {"type": "poll_vote", "poll_id": instance.option.poll.id}
        )


@receiver(post_save, sender=Blog)
def blog_created_notification(sender, instance, created, **kwargs):
    if created and instance.user:
        users = User.objects.exclude(id=instance.user.id)
        if users.exists():
            notify_users(
                users,
                f"New blog post",
                f"{instance.user.get_full_name()} posted: {instance.title}",
                {"type": "new_blog", "blog_id": instance.id}
            )


@receiver(m2m_changed, sender=TripLocation.liked_users.through)
def trip_location_liked_notification(sender, instance, action, pk_set, **kwargs):
    if action == "post_add":
        for user_id in pk_set:
            user = User.objects.get(id=user_id)
            if instance.trip_preference and instance.trip_preference.user and instance.trip_preference.user != user:
                notify_users(
                    [instance.trip_preference.user],
                    "Location Liked",
                    f"{user.get_full_name()} liked your suggested location '{instance.location.city_name}'",
                    {"type": "location_liked", "trip_id": instance.trip_plan.id, "location_id": instance.id}
                )


@receiver(post_save, sender=PasswordResetOTP)
def password_reset_otp_notification(sender, instance, created, **kwargs):
    if created:
        notify_users(
            [instance.user],
            "Password Reset OTP",
            f"Your OTP for password reset is: {instance.code}",
            {"type": "password_reset_otp"}
        )
