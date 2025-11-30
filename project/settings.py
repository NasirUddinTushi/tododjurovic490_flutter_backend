# import os
from pathlib import Path
from datetime import timedelta
from decouple import config  # noqa: F401
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.apps import apps

# from decouple import config


# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-i8t%%bq1w1mch297#ie-zasl(5mu5u+*%0%jx90km(e#kez=2e"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ["*"]



# ------------------------------
# Firebase notification settings
# ------------------------------

# FIREBASE credentials file path

_cred_path = config("FIREBASE_CREDENTIALS_FILE", default=".secrets/firebase.json")
_cred_path = Path(_cred_path)
if not _cred_path.is_absolute():
    _cred_path = (BASE_DIR / _cred_path).resolve()
FIREBASE_CREDENTIALS_FILE = str(_cred_path)


# Application definition

INSTALLED_APPS = [
    "daphne",
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    "unfold.contrib.import_export",
    "unfold.contrib.guardian",
    "unfold.contrib.simple_history",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # # Cloudinary settings
    # 'cloudinary',
    # 'cloudinary_storage',
    # 'django.contrib.staticfiles',
    # local apps
    "apps.account",
    "apps.blog",
    "apps.trips",
    "apps.profiles",
    "apps.chat",
    "apps.notifications",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# WSGI_APPLICATION = "project.wsgi.application"
ASGI_APPLICATION = "project.asgi.application"


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# {
#     "type": "vote",
#     "poll_id": 10,
#     "option_id": 13
# }

# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.mysql",
#         "NAME": config("DB_NAME"),
#         "USER": config("DB_USER"),
#         "PASSWORD": config("DB_PASSWORD"),
#         "HOST": config("DB_HOST"),
#         "PORT": "3306",
#         "OPTIONS": {
#             "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
#         },
#     }
# }


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [
    BASE_DIR / "static",
]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# CUSTOM CONFIGURATIONS

AUTH_USER_MODEL = "account.User"


REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        
        "rest_framework.authentication.SessionAuthentication",
	#"rest_framework_simplejwt.authentication.JWTAuthentication",
	"rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ),
#    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "EXCEPTION_HANDLER": "project.custom_exception.custom_exception_handler",
    
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=24),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}

CSRF_TRUSTED_ORIGINS = [
	'https://todo.softvencealpha.com'
]

# settings.py
GEONAMES_USERNAME = "todo"

FOURSQUARE_API_KEY = "JXHYYN1PYRJGGROQDTZA5T1DVDOBQBALQMU2IZQTTL0015FN"



# GOOGLE_PLACES_API_KEY = "AIzaSyDvixZcfHWROvElbnVYUuS4R7d4QL4f9Ps"

GOOGLE_MAPS_API_KEY = "AIzaSyA4oqrUR8N_f1cN-cGCVie_7kF_LW8EsTE"

# AUTHENTICATION_BACKENDS = ['apps.account.backends.EmailBackend']

# Email sending setup
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"  # or your SMTP provider
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = "towhidulislam.mail@gmail.com"
EMAIL_HOST_PASSWORD = "jeoh yaiz zboi fewu"

DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
ADMIN_EMAIL = "towhidulislam.mail@gmail.com"


CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer'
    }
}
# CLOUDINARY_STORAGE = {
#     'CLOUD_NAME': config('CLOUDINARY_CLOUD_NAME'),
#     'API_KEY': config('CLOUDINARY_API_KEY'),
#     'API_SECRET': config('CLOUDINARY_API_SECRET'),
# }

# DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'

# Unfold Admin Configuration
UNFOLD = {
    "SITE_TITLE": "Let's Trip",
    "SITE_HEADER": "Let's Trip Administration",
    "SITE_LOGO": {
        "light": lambda request: "/static/admin/img/bbbb.png",
        "dark": lambda request: "/static/admin/img/bbbb.png",
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Dashboard"),
                "items": [
                    {
                        "title": _("Dashboard"),
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": _("User Management"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Users"),
                        "icon": "people",
                        "link": reverse_lazy("admin:account_user_changelist"),
                        "badge": lambda request: apps.get_model('account', 'user').objects.filter(is_active=True).count(),
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Blog Management"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Blogs"),
                        "icon": "article",
                        "link": reverse_lazy("admin:blog_blog_changelist"),
                        "badge": lambda request: apps.get_model('blog', 'blog').objects.count(),
                    },
                ],
            },
            {
                "title": _("Trip Management"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Trip Plans"),
                        "icon": "map",
                        "link": reverse_lazy("admin:trips_tripplan_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'tripplan').objects.count(),
                    },
                    {
                        "title": _("Trip Preferences"),
                        "icon": "tune",
                        "link": reverse_lazy("admin:trips_trippreference_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'trippreference').objects.count(),
                    },
                    {
                        "title": _("Trip Invitations"),
                        "icon": "mail",
                        "link": reverse_lazy("admin:trips_tripinvitation_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'tripinvitation').objects.filter(status="pending").count(),
                    },
                    {
                        "title": _("Trip Interests"),
                        "icon": "interests",
                        "link": reverse_lazy("admin:trips_tripinterest_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'tripinterest').objects.count(),
                    },
                    {
                        "title": _("Locations"),
                        "icon": "location_on",
                        "link": reverse_lazy("admin:trips_location_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'location').objects.count(),
                    },
                    {
                        "title": _("Popular Destinations"),
                        "icon": "star",
                        "link": reverse_lazy("admin:trips_populardestination_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'populardestination').objects.count(),
                    },
                    {
                        "title": _("Trip Locations"),
                        "icon": "place",
                        "link": reverse_lazy("admin:trips_triplocation_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'triplocation').objects.count(),
                    },
                    {
                        "title": _("Slide Images"),
                        "icon": "image",
                        "link": reverse_lazy("admin:trips_slideimage_changelist"),
                        "badge": lambda request: apps.get_model('trips', 'slideimage').objects.filter(is_show=True).count(),
                    },
                ],
            },
            {
                "title": _("Chat Management"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Group Messages"),
                        "icon": "chat",
                        "link": reverse_lazy("admin:chat_groupmessage_changelist"),
                        "badge": lambda request: apps.get_model('chat', 'groupmessage').objects.count(),
                    },
                    {
                        "title": _("Polls"),
                        "icon": "poll",
                        "link": reverse_lazy("admin:chat_poll_changelist"),
                        "badge": lambda request: apps.get_model('chat', 'poll').objects.count(),
                    },
                    {
                        "title": _("Poll Options"),
                        "icon": "list",
                        "link": reverse_lazy("admin:chat_polloption_changelist"),
                        "badge": lambda request: apps.get_model('chat', 'polloption').objects.count(),
                    },
                    {
                        "title": _("Votes"),
                        "icon": "thumb_up",
                        "link": reverse_lazy("admin:chat_vote_changelist"),
                        "badge": lambda request: apps.get_model('chat', 'vote').objects.count(),
                    },
                ],
            },
            {
                "title": _("Notifications"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Devices"),
                        "icon": "devices",
                        "link": reverse_lazy("admin:notifications_device_changelist"),
                        "badge": lambda request: apps.get_model('notifications', 'device').objects.count(),
                    },
                    {
                        "title": _("Notifications"),
                        "icon": "notifications",
                        "link": reverse_lazy("admin:notifications_notification_changelist"),
                        "badge": lambda request: apps.get_model('notifications', 'notification').objects.filter(is_read=False).count(),
                    },
                ],
            },
            {
                "title": _("Site Content"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Privacy Policy"),
                        "icon": "policy",
                        "link": reverse_lazy("admin:profiles_privacypolicy_changelist"),
                        "badge": lambda request: apps.get_model('profiles', 'privacypolicy').objects.count(),
                    },
                    {
                        "title": _("Terms & Conditions"),
                        "icon": "description",
                        "link": reverse_lazy("admin:profiles_termsandconditions_changelist"),
                        "badge": lambda request: apps.get_model('profiles', 'termsandconditions').objects.count(),
                    },
                    {
                        "title": _("FAQs"),
                        "icon": "help",
                        "link": reverse_lazy("admin:profiles_faq_changelist"),
                        "badge": lambda request: apps.get_model('profiles', 'faq').objects.count(),
                    },
                ],
            },
        ],
    },
    "DASHBOARD_CALLBACK": "apps.blog.views.dashboard_callback",
    "DASHBOARD_TEMPLATE": "admin/index.html",
}
