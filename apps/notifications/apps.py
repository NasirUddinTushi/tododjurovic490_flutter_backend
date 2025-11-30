from django.apps import AppConfig
from django.conf import settings
import firebase_admin
from firebase_admin import credentials

class NotificationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notifications"  

    def ready(self):
        # ------------------------------
        # Import signals to connect them
        # ------------------------------
        import apps.notifications.signals  # signal handlers automatically connect 

        # ------------------------------
        # Initialize Firebase Admin SDK
        # ------------------------------
        if not firebase_admin._apps:  # check if already initialized
            try:
                if getattr(settings, "FIREBASE_CREDENTIALS_FILE", None):
                    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_FILE)
                    firebase_admin.initialize_app(cred)
                else:
                    
                    firebase_admin.initialize_app()
            except Exception as e:
                # error pass or logging 
                import logging
                logging.warning(f"Firebase initialization failed: {e}")
