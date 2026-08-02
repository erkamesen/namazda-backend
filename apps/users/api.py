from __future__ import annotations

from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.models import User
from apps.users.serializers import (
    PrivacySettingsSerializer,
    UserLoginSerializer,
    UserRegistrationSerializer,
    UserSerializer,
)


class AuthViewSet(viewsets.GenericViewSet):
    queryset = User.objects.all()
    # Declared here so the per-action `throttle_scope=` overrides below are
    # accepted: `as_view()` rejects any initkwarg that is not already a class
    # attribute. Actions without an override fall back to this scope.
    throttle_scope = "auth"

    @extend_schema(request=UserRegistrationSerializer, responses=UserSerializer)
    @action(detail=False, methods=["post"], permission_classes=[AllowAny], throttle_scope="auth")
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=UserLoginSerializer, responses=UserSerializer)
    @action(detail=False, methods=["post"], permission_classes=[AllowAny], throttle_scope="auth")
    def login(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        # `validate()` hands back the User instance itself, which JSON cannot
        # encode. Serialize it here so the response is {user, access, refresh}.
        return Response(
            {
                "user": UserSerializer(data["user"]).data,
                "access": data["access"],
                "refresh": data["refresh"],
            }
        )

    @action(detail=False, methods=["post"])
    def logout(self, request):
        refresh = request.data.get("refresh")
        if refresh:
            token = RefreshToken(refresh)
            token.blacklist()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["post"], permission_classes=[AllowAny], url_path="token/refresh")
    def token_refresh(self, request):
        view = TokenRefreshView.as_view()
        return view(request._request)


class ProfileView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PrivacySettingsView(APIView):
    def get(self, request):
        return Response(PrivacySettingsSerializer(request.user.privacy_settings).data)

    def patch(self, request):
        serializer = PrivacySettingsSerializer(
            request.user.privacy_settings,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
