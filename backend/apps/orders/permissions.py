from rest_framework.permissions import BasePermission

from apps.users.models import User


class IsBuyer(BasePermission):
    """Permission for authenticated buyers only."""

    message = "Only buyers can access this resource."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.BUYER
        )