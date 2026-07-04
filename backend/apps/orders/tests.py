from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.orders.models import Cart, Order
from apps.products.models import Product
from apps.users.models import User


class AddToCartTests(APITestCase):
    def setUp(self):
        self.add_url = reverse("cart-item-add")
        self.seller = User.objects.create_user(
            username="seller1", email="seller1@test.com",
            password="Pass123!", role=User.Role.SELLER,
        )
        self.buyer = User.objects.create_user(
            username="buyer1", email="buyer1@test.com",
            password="Pass123!", role=User.Role.BUYER,
        )
        self.product = Product.objects.create(
            seller=self.seller, product_name="Shirt", price=100, stock=5,
        )

    def test_buyer_can_add_product_to_cart(self):
        self.client.force_authenticate(user=self.buyer)
        response = self.client.post(
            self.add_url, {"product_id": self.product.id, "quantity": 2}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["items"][0]["quantity"], 2)

    def test_adding_same_product_twice_increases_quantity(self):
        self.client.force_authenticate(user=self.buyer)
        self.client.post(self.add_url, {"product_id": self.product.id, "quantity": 2}, format="json")
        response = self.client.post(self.add_url, {"product_id": self.product.id, "quantity": 3}, format="json")

        self.assertEqual(len(response.data["items"]), 1)
        self.assertEqual(response.data["items"][0]["quantity"], 5)

    def test_cannot_add_more_than_available_stock(self):
        self.client.force_authenticate(user=self.buyer)
        response = self.client.post(
            self.add_url, {"product_id": self.product.id, "quantity": 10}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_seller_cannot_access_cart(self):
        self.client.force_authenticate(user=self.seller)
        response = self.client.post(
            self.add_url, {"product_id": self.product.id, "quantity": 1}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_no_orphan_cart_item_when_stock_insufficient(self):
        self.client.force_authenticate(user=self.buyer)
        response = self.client.post(
            self.add_url, {"product_id": self.product.id, "quantity": 10}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        cart = Cart.objects.filter(buyer=self.buyer).first()
        if cart:
            self.assertEqual(cart.items.count(), 0)
        else:
            pass


class CheckoutTests(APITestCase):
    def setUp(self):
        self.checkout_url = reverse("checkout")
        self.add_url = reverse("cart-item-add")
        self.seller = User.objects.create_user(
            username="seller1", email="seller1@test.com",
            password="Pass123!", role=User.Role.SELLER,
        )
        self.buyer = User.objects.create_user(
            username="buyer1", email="buyer1@test.com",
            password="Pass123!", role=User.Role.BUYER,
        )
        self.product = Product.objects.create(
            seller=self.seller, product_name="Shirt", price=100, stock=3,
        )
        self.client.force_authenticate(user=self.buyer)

    def test_checkout_fails_with_empty_cart(self):
        response = self.client.post(self.checkout_url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_checkout_success_deducts_stock_and_creates_order(self):
        self.client.post(self.add_url, {"product_id": self.product.id, "quantity": 2}, format="json")
        response = self.client.post(self.checkout_url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["total_price"], "200.00")

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)

    def test_checkout_snapshots_price_at_purchase(self):
        self.client.post(self.add_url, {"product_id": self.product.id, "quantity": 1}, format="json")
        self.client.post(self.checkout_url, {}, format="json")

        self.product.price = Decimal("999.00")
        self.product.save()

        order = Order.objects.get(buyer=self.buyer)
        order_item = order.items.first()
        self.assertEqual(order_item.price_at_purchase, Decimal("100.00"))

    def test_checkout_clears_cart(self):
        self.client.post(self.add_url, {"product_id": self.product.id, "quantity": 1}, format="json")
        self.client.post(self.checkout_url, {}, format="json")

        cart = Cart.objects.get(buyer=self.buyer)
        self.assertEqual(cart.items.count(), 0)

    def test_checkout_fails_when_requesting_more_than_stock(self):

        self.client.post(self.add_url, {"product_id": self.product.id, "quantity": 2}, format="json")

        self.product.stock = 1
        self.product.save()

        response = self.client.post(self.checkout_url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)


class OrderListTests(APITestCase):
    def setUp(self):
        self.order_list_url = reverse("order-list")
        self.buyer = User.objects.create_user(
            username="buyer1", email="buyer1@test.com",
            password="Pass123!", role=User.Role.BUYER,
        )

    def test_requires_authentication(self):
        response = self.client.get(self.order_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_buyer_sees_only_own_orders(self):
        other_buyer = User.objects.create_user(
            username="buyer2", email="buyer2@test.com",
            password="Pass123!", role=User.Role.BUYER,
        )
        Order.objects.create(buyer=self.buyer, total_price=100)
        Order.objects.create(buyer=other_buyer, total_price=200)

        self.client.force_authenticate(user=self.buyer)
        response = self.client.get(self.order_list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)