from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.users.models import User


class RegisterTests(APITestCase):
    """Tests for POST /api/users/register/"""

    def setUp(self):
        self.url = reverse("user-register")
        self.valid_payload = {
            "username": "seller1",
            "email": "seller1@example.com",
            "password": "Seller1!123",
            "password_confirm": "Seller1!123",
            "role": "seller",
        }

    def test_register_success_and_password_hashed(self):
        response = self.client.post(self.url, self.valid_payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="seller1")
        self.assertEqual(user.role, User.Role.SELLER)
        self.assertNotEqual(user.password, self.valid_payload["password"])
        self.assertTrue(user.check_password(self.valid_payload["password"]))

    def test_register_response_excludes_password(self):
        response = self.client.post(self.url, self.valid_payload, format="json")
        self.assertNotIn("password", response.data)

    def test_register_fails_mismatched_password(self):
        payload = {**self.valid_payload, "password_confirm": "DifferentPass123!"}
        response = self.client.post(self.url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password_confirm", response.data)

    def test_register_fails_invalid_role(self):
        payload = {**self.valid_payload, "username": "weird", "role": "admin"}
        response = self.client.post(self.url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("role", response.data)

    def test_register_fails_duplicate_username(self):
        self.client.post(self.url, self.valid_payload, format="json")
        response = self.client.post(self.url, self.valid_payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    """Tests for POST /api/auth/login/"""

    def setUp(self):
        self.login_url = reverse("token_obtain_pair")
        self.user = User.objects.create_user(
            username="buyer1",
            email="buyer1@example.com",
            password="Buyer1!123",
            role=User.Role.BUYER,
        )

    def test_login_success_returns_access_and_refresh_token(self):
        response = self.client.post(
            self.login_url,
            {"username": "buyer1", "password": "Buyer1!123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_fails_with_wrong_password(self):
        response = self.client.post(
            self.login_url,
            {"username": "buyer1", "password": "WrongPassword"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class MeEndpointTests(APITestCase):
    """Tests for GET /api/users/me/"""

    def setUp(self):
        self.me_url = reverse("user-me")
        self.user = User.objects.create_user(
            username="seller2",
            email="seller2@example.com",
            password="Seller2!123",
            role=User.Role.SELLER,
        )

    def test_me_requires_authentication(self):
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_current_user_role(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["role"], "seller")
        self.assertEqual(response.data["username"], "seller2")
        self.assertNotIn("password", response.data)