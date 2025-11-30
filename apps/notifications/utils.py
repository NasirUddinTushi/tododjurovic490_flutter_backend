from django.utils import timezone
from django.db import transaction

from apps.notifications.models import Notification, Device
from apps.notifications.fcm import send_multicast


def notify_users(users, title: str, body: str, data: dict | None = None):
    

    if not users:
        return

    notifications = []
    tokens = []

    with transaction.atomic():
        for user in users:
            # Save notification in DB
            notif = Notification.objects.create(
                user=user,
                title=title,
                body=body,
                data=data or {},
                is_read=False,
                created_at=timezone.now(),
            )
            notifications.append(notif)

            # Collect all active device tokens
            user_tokens = list(Device.objects.filter(user=user).values_list("token", flat=True))
            tokens.extend(user_tokens)

    # FCM push (if tokens exist)
    if tokens:
        try:
            send_multicast(tokens, title, body, data=data)
        except Exception as e:
            # Log the error, but don't break DB save
            print(f"FCM error: {e}")

    return notifications
