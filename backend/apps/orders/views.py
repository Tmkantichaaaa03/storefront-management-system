from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Cart, CartItem, Order, OrderItem
from apps.orders.permissions import IsBuyer
from apps.orders.serializers import AddToCartSerializer, CartSerializer, OrderSerializer
from apps.products.models import Product


class CartView(APIView):
    """Retrieve the authenticated buyer's cart."""

    permission_classes = [IsAuthenticated, IsBuyer]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(buyer=request.user)
        return Response(CartSerializer(cart).data)


class CartItemView(APIView):
    """Add and remove items from the shopping cart."""

    permission_classes = [IsAuthenticated, IsBuyer]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart, _ = Cart.objects.get_or_create(buyer=request.user)
        product_id = serializer.validated_data["product_id"]
        quantity = serializer.validated_data["quantity"]

        product = get_object_or_404(Product, id=product_id)

        # Prevent the total quantity in the cart from exceeding available stock.
        existing_item = CartItem.objects.filter(cart=cart, product_id=product_id).first()
        current_quantity = existing_item.quantity if existing_item else 0

        if current_quantity + quantity > product.stock:
            return Response(
                {"detail": f"Cannot add more than available stock ({product.stock})."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update the existing cart item instead of creating a duplicate.
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_id=product_id,
            defaults={"quantity": quantity},
        )
        if not created:
            item.quantity += quantity
            item.save()

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

    def delete(self, request, item_id):
        cart = get_object_or_404(Cart, buyer=request.user)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        item.delete()
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)


class CheckoutView(APIView):
    """Create an order from the current shopping cart."""

    permission_classes = [IsAuthenticated, IsBuyer]

    def post(self, request):

        cart, created = Cart.objects.get_or_create(buyer=request.user)
        items = list(cart.items.select_related("product"))

        if not items:
            return Response(
                {"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            # Lock products to prevent concurrent stock updates.
            product_ids = [item.product_id for item in items]
            products = {
                p.id: p
                for p in Product.objects.select_for_update().filter(id__in=product_ids)
            }

            # Check stock for each item before proceeding.
            for item in items:
                product = products[item.product_id]
                if item.quantity > product.stock:
                    transaction.set_rollback(True) 
                    return Response(
                        {
                            "detail": f"Insufficient stock for '{product.product_name}'. "
                            f"Only {product.stock} left."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

            total_price = sum(
                products[item.product_id].price * item.quantity for item in items
            )
            order = Order.objects.create(buyer=request.user, total_price=total_price)

            for item in items:
                product = products[item.product_id]
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item.quantity,
                    price_at_purchase=product.price,
                )
            
                product.stock -= item.quantity
                product.save()

            cart.items.all().delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderListView(APIView):
    """Retrieve the current user's orders."""

    permission_classes = [IsAuthenticated, IsBuyer]

    def get(self, request):
        orders = Order.objects.filter(buyer=request.user).prefetch_related("items")
        return Response(OrderSerializer(orders, many=True).data)