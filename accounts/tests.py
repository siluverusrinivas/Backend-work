from django.contrib.auth.hashers import make_password
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from .models import User


class UserLoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(
            name="Test User",
            email="test@example.com",
            password=make_password("correct-password"),
        )

    def test_login_returns_valid_access_and_refresh_tokens(self):
        response = self.client.post(
            reverse("user-login"),
            {"email": self.user.email, "password": "correct-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["user"]["id"], self.user.id)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(
            AccessToken(response.data["access"])["user_id"],
            str(self.user.id),
        )
        self.assertEqual(
            RefreshToken(response.data["refresh"])["user_id"],
            str(self.user.id),
        )
        self.assertEqual(AccessToken(response.data["access"])["role"], self.user.role)
        self.assertEqual(
            RefreshToken(response.data["refresh"])["role"],
            self.user.role,
        )
        self.assertEqual(response.data["user"]["role"], self.user.role)

    def test_login_rejects_an_incorrect_password(self):
        response = self.client.post(
            reverse("user-login"),
            {"email": self.user.email, "password": "wrong-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_rejects_inactive_users(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("user-login"),
            {"email": self.user.email, "password": "correct-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_endpoint_returns_a_new_access_token(self):
        refresh_token = RefreshToken.for_user(self.user)
        response = self.client.post(
            reverse("token-refresh"),
            {"refresh": str(refresh_token)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            AccessToken(response.data["access"])["user_id"],
            str(self.user.id),
        )

    def test_refresh_endpoint_rejects_inactive_users(self):
        refresh_token = RefreshToken.for_user(self.user)
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("token-refresh"),
            {"refresh": str(refresh_token)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
