from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        SELLER = "seller", "Seller"
        BUYER = "buyer", "Buyer"

    email = models.EmailField(
        "email address",
        unique=True,
        help_text="Can be used for login.",
    )

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        help_text="Defines the user's role (seller or buyer).",
    )

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_seller(self) -> bool:
        return self.role == self.Role.SELLER

    @property
    def is_buyer(self) -> bool:
        return self.role == self.Role.BUYER