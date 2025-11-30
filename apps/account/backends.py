# apps/account/backends.py
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
import logging

logger = logging.getLogger(__name__)


class EmailBackend(ModelBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        UserModel = get_user_model()
        try:
            user = UserModel.objects.get(email__iexact=email)
        except UserModel.DoesNotExist:
            logger.warning(f"Authentication failed: User with email {email} not found")
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            logger.info(f"User {email} authenticated successfully")
            return user
        logger.warning(f"Authentication failed: Invalid password for {email}")
        return None
