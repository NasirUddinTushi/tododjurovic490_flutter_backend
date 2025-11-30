from django.urls import path
from .views import (
    RegisterDeviceView, DeleteDeviceView,
    UnreadCountView, NotificationListView, SingleNotificationDeleteView, AllNotificationDeleteView
)

urlpatterns = [
    path("register/", RegisterDeviceView.as_view(), name="notifications-register"),
    path("delete-device/", DeleteDeviceView.as_view(), name="notifications-delete-device"),
    path("unread-count/", UnreadCountView.as_view(), name="notifications-unread-count"),
    path("list/", NotificationListView.as_view(), name="notifications-list"),
    path("<int:id>/delete/", SingleNotificationDeleteView.as_view(), name="delete-single-notification"),
    path("delete/all/", AllNotificationDeleteView.as_view(), name="delete-all-notifications"),
]
