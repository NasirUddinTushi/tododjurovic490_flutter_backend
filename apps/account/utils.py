from django.core.mail import send_mail
from threading import Thread
import logging

logger = logging.getLogger(__name__)


def send_async_email(subject, message, from_email, recipient_list):
    def _send():
        try:
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")

    Thread(target=_send).start()
