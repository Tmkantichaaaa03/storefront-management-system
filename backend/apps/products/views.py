from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from apps.products.models import Product
from apps.products.permissions import IsSellerOwnerOrReadOnly
from apps.products.serializers import ProductSerializer
from apps.users.models import User


class ProductViewSet(viewsets.ModelViewSet):
    """Provide CRUD operations for products in the marketplace."""

    queryset = Product.objects.select_related("seller").all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsSellerOwnerOrReadOnly]
    filterset_fields = ["seller"]
    search_fields = ["product_name", "description"]
    ordering_fields = ["price", "created_at"]

    def perform_create(self, serializer):
        if self.request.user.role != User.Role.SELLER:
            raise PermissionDenied("Only sellers can create products.")
        
        # Assign the authenticated user as the product owner.
        serializer.save(seller=self.request.user)