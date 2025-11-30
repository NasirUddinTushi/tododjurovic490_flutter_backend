from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import DeviceSerializer, NotificationSerializer
from .models import Notification, Device
from django.utils import timezone
from .fcm import send_multicast


class RegisterDeviceView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = DeviceSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        token = ser.validated_data["token"]

        device, created = Device.objects.get_or_create(
            token=token,
            defaults={"user": request.user if request.user.is_authenticated else None},
        )
        if not created:
            if request.user.is_authenticated and device.user != request.user:
                device.user = request.user
            device.last_seen = timezone.now()
            device.save()

        return Response(
            {
                "status": True,
                "message": "Device registered successfully" if created else "Device updated successfully",
                "data": {"created": created},
            },
            status=status.HTTP_200_OK,
        )


class DeleteDeviceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        token = request.data.get("token")
        if not token:
            return Response(
                {"status": False, "message": "Token is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        deleted, _ = Device.objects.filter(token=token, user=request.user).delete()
        return Response(
            {
                "status": True,
                "message": "Device deleted successfully" if deleted else "No device found",
                "data": {"deleted": deleted},
            },
            status=status.HTTP_200_OK,
        )


class UnreadCountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response(
            {
                "status": True,
                "message": "Unread notification count fetched successfully",
                "data": {"unread_count": count},
            },
            status=status.HTTP_200_OK,
        )


class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
        ser = NotificationSerializer(notifications, many=True)
        return Response(
            {
                "status": True,
                "message": "Notifications fetched successfully",
                "data": ser.data,
            },
            status=status.HTTP_200_OK,
        )


# ---- Delete a single notification ----
class SingleNotificationDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, id):
        deleted, _ = Notification.objects.filter(id=id, user=request.user).delete()
        if deleted:
            return Response(
                {"status": True, "message": "Notification deleted successfully"},
                status=status.HTTP_200_OK,
            )
        return Response(
            {"status": False, "message": "No notification found with this ID"},
            status=status.HTTP_404_NOT_FOUND,
        )


# ---- Delete all notifications ----
class AllNotificationDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        deleted, _ = Notification.objects.filter(user=request.user).delete()
        if deleted:
            return Response(
                {"status": True, "message": f"All ({deleted}) notifications deleted successfully"},
                status=status.HTTP_200_OK,
            )
        return Response(
            {"status": False, "message": "No notifications to delete"},
            status=status.HTTP_404_NOT_FOUND,
        )