import django_filters
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from apps.products.models import Product
from apps.products.permissions import IsSellerOwnerOrReadOnly
from apps.products.serializers import ProductSerializer
from apps.users.models import User


class ProductFilter(django_filters.FilterSet):
    """Allow buyers to filter products by price range and stock status."""

    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")

    class Meta:
        model = Product
        fields = ["seller", "min_price", "max_price", "in_stock"]

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(stock__gt=0) if value else queryset.filter(stock=0)


class ProductViewSet(viewsets.ModelViewSet):
    """Provide CRUD operations for products in the marketplace."""

    queryset = Product.objects.select_related("seller").all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsSellerOwnerOrReadOnly]
    filterset_class = ProductFilter
    search_fields = ["product_name", "description"]
    ordering_fields = ["price", "created_at"]

    def perform_create(self, serializer):
        if self.request.user.role != User.Role.SELLER:
            raise PermissionDenied("Only sellers can create products.")

        # Assign the authenticated user as the product owner.
        serializer.save(seller=self.request.user)