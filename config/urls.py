from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from apps.checkins.api import CheckInViewSet, FeedView
from apps.groups.api import GroupJoinView, GroupMembershipViewSet, GroupViewSet
from apps.invitations.api import PrayerInvitationViewSet
from apps.mosques.api import MosqueViewSet
from apps.notifications.api import NotificationViewSet
from apps.prayer_times.api import DailyPrayerTimesView, QiblaView
from apps.users.api import AuthViewSet, PrivacySettingsView, ProfileView
from apps.analytics.api import TodayStatsView

router = DefaultRouter()
router.register("auth", AuthViewSet, basename="auth")
router.register("mosques", MosqueViewSet, basename="mosques")
router.register("checkins", CheckInViewSet, basename="checkins")
router.register("groups", GroupViewSet, basename="groups")
router.register("prayer-invitations", PrayerInvitationViewSet, basename="prayer-invitations")
router.register("notifications", NotificationViewSet, basename="notifications")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/", include(router.urls)),
    path("api/v1/feed/", FeedView.as_view(), name="feed"),
    path("api/v1/groups/join/", GroupJoinView.as_view(), name="group-join"),
    path("api/v1/me/privacy-settings/", PrivacySettingsView.as_view(), name="privacy-settings"),
    path("api/v1/auth/me/", ProfileView.as_view(), name="profile"),
    path("api/v1/prayer-times/daily/", DailyPrayerTimesView.as_view(), name="daily-prayer-times"),
    path("api/v1/qibla/", QiblaView.as_view(), name="qibla"),
    path("api/v1/stats/today/", TodayStatsView.as_view(), name="today-stats"),
]
