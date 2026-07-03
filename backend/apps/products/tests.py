from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.products.models import Product
from apps.users.models import User


class ProductListTests(APITestCase):
    """Tests for product creation."""

    def setUp(self):
        self.list_url = reverse("product-list")
        self.seller = User.objects.create_user(
            username="seller1",
            email="seller1@test.com",
            password="Pass123!",
            role=User.Role.SELLER,
        )
        Product.objects.create(
            seller=self.seller, 
            product_name="Test Product",
            price=100, 
            stock=5,
        )

    def test_anyone_can_list_products_without_login(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class ProductCreateTests(APITestCase):
    """Tests for GET /api/products/."""

    def setUp(self):
        self.list_url = reverse("product-list")
        self.seller = User.objects.create_user(
            username="seller1", 
            email="seller1@test.com",
            password="Pass123!", 
            role=User.Role.SELLER,
        )
        self.buyer = User.objects.create_user(
            username="buyer1", 
            email="buyer1@test.com",
            password="Pass123!", 
            role=User.Role.BUYER,
        )
        self.valid_payload = {
            "product_name": "New Product",
            "description": "A great product",
            "price": "199.99",
            "stock": 10,
        }

    def test_unauthenticated_user_cannot_create_product(self):
        response = self.client.post(self.list_url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_buyer_cannot_create_product(self):
        self.client.force_authenticate(user=self.buyer)
        response = self.client.post(self.list_url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_seller_can_create_product(self):
        self.client.force_authenticate(user=self.seller)
        response = self.client.post(self.list_url, self.valid_payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["seller"], self.seller.id)

    def test_client_cannot_spoof_seller_field(self):
        """Clients cannot assign the seller field directly."""
        other_seller = User.objects.create_user(
            username="seller2", 
            email="seller2@test.com",
            password="Pass123!", 
            role=User.Role.SELLER,
        )
        self.client.force_authenticate(user=self.seller)
        payload = {**self.valid_payload, "seller": other_seller.id}
        response = self.client.post(self.list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["seller"], self.seller.id)

    def test_create_fails_with_negative_price(self):
        self.client.force_authenticate(user=self.seller)
        payload = {**self.valid_payload, "price": "-10.00"}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_fails_with_negative_stock(self):
        self.client.force_authenticate(user=self.seller)
        payload = {**self.valid_payload, "stock": -5}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ProductOwnershipTests(APITestCase):
    """Tests for product update and delete permissions."""

    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner", 
            email="owner@test.com",
            password="Pass123!", 
            role=User.Role.SELLER,
        )
        self.other_seller = User.objects.create_user(
            username="other_seller", 
            email="other@test.com",
            password="Pass123!", 
            role=User.Role.SELLER,
        )
        self.product = Product.objects.create(
            seller=self.owner, 
            product_name="Owner's Product",
            price=100, stock=5,
        )
        self.detail_url = reverse("product-detail", args=[self.product.id])

    def test_owner_can_update_own_product(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.patch(
            self.detail_url, {"product_name": "Updated Name"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["product_name"], "Updated Name")

    def test_other_seller_cannot_update_someone_elses_product(self):
        self.client.force_authenticate(user=self.other_seller)
        response = self.client.patch(
            self.detail_url, {"product_name": "Hacked Name"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Ensure the product remains unchanged in the database.
        self.product.refresh_from_db()
        self.assertEqual(self.product.product_name, "Owner's Product")

    def test_owner_can_delete_own_product(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(id=self.product.id).exists())

    def test_other_seller_cannot_delete_someone_elses_product(self):
        self.client.force_authenticate(user=self.other_seller)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Product.objects.filter(id=self.product.id).exists())