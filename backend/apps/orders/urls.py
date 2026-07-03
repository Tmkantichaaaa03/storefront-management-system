from django.urls import path

from apps.orders.views import CartItemView, CartView, CheckoutView, OrderListView

urlpatterns = [
    path("cart/", CartView.as_view(), name="cart-detail"),
    path("cart/items/", CartItemView.as_view(), name="cart-item-add"),
    path("cart/items/<int:item_id>/", CartItemView.as_view(), name="cart-item-delete"),
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("", OrderListView.as_view(), name="order-list"),
]