from rest_framework import serializers
from apps.products.models import Product


class ProductSerializer(serializers.ModelSerializer):
    """Serialize product data for marketplace APIs."""

    # The seller is assigned from the authenticated user.
    seller_username = serializers.CharField(
        source="seller.username", 
        read_only=True
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "seller",
            "seller_username",
            "product_name",
            "description",
            "price",
            "stock",
            "image",
            "is_in_stock",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "seller", "is_in_stock", "created_at", "updated_at"]

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock cannot be negative.")
        return value