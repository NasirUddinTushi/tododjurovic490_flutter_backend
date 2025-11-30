from firebase_admin import messaging, credentials, initialize_app, _apps
from django.conf import settings

# Initialize Firebase app only once
if not _apps:
    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_FILE)
    initialize_app(cred)


def send_to_token(token: str, title: str, body: str, data: dict = None):
    
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        token=token,
        data=data or {},
        android=messaging.AndroidConfig(
            priority="high",
            notification=messaging.AndroidNotification(channel_id="default", sound="default")
        ),
        apns=messaging.APNSConfig(
            payload=messaging.APNSPayload(
                aps=messaging.Aps(sound="default")
            )
        ),
        webpush=messaging.WebpushConfig(headers={"Urgency": "high"})
    )
    return messaging.send(message)


def send_multicast(tokens: list[str], title: str, body: str, data: dict = None):
    
    if not tokens:
        return {"success": 0, "failure": 0, "message": "No tokens provided"}

    # Check if send_multicast exists
    if hasattr(messaging, "send_multicast"):
        message = messaging.MulticastMessage(
            notification=messaging.Notification(title=title, body=body),
            tokens=tokens,
            data=data or {}
        )
        return messaging.send_multicast(message)
    else:
        # Old SDK fallback: loop over tokens
        success, failure = 0, 0
        for token in tokens:
            try:
                send_to_token(token, title, body, data)
                success += 1
            except Exception:
                failure += 1
        return {"success": success, "failure": failure}


def subscribe_tokens(tokens: list[str], topic: str):
    
    if not tokens or not topic:
        return {"success": 0, "failure": 0}
    response = messaging.subscribe_to_topic(tokens, topic)
    return {"success": response.success_count, "failure": response.failure_count}


def send_to_topic(topic: str, title: str, body: str, data: dict = None):
 
    if not topic:
        return None
    message = messaging.Message(
        notification=messaging.Notification(title=title, body=body),
        topic=topic,
        data=data or {}
    )
    return messaging.send(message)
