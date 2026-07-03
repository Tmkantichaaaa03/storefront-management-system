from rest_framework import permissions


class IsSellerOwnerOrReadOnly(permissions.BasePermission):
    """Allow read access to all users and write access only to the product owner."""

    def has_object_permission(self, request, view, obj):
        # Allow read-only requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.seller == request.user