"""MenuItem domain model representing a single dish or drink."""

import math
from typing import Any


class MenuItem:
    """Represents a single food or drink item on the restaurant menu."""

    def __init__(
        self,
        item_id: int,
        name: str,
        category: str,
        price: float,
        available: bool = True,
    ) -> None:
        """Initialize a MenuItem with validated attributes."""
        if isinstance(item_id, bool) or not isinstance(item_id, int) or item_id < 1:
            raise ValueError("Item ID must be a positive integer.")

        self._item_id = item_id
        self.name = name
        self.category = category
        self.price = price
        self.available = available

    @property
    def item_id(self) -> int:
        """Return the unique menu item identifier."""
        return self._item_id

    @property
    def name(self) -> str:
        """Return the item name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Validate and set the item name."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Menu item name cannot be empty.")
        self._name = value.strip()

    @property
    def category(self) -> str:
        """Return the item category."""
        return self._category

    @category.setter
    def category(self, value: str) -> None:
        """Validate and set the item category."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Menu item category cannot be empty.")
        self._category = value.strip()

    @property
    def price(self) -> float:
        """Return the unit price in Naira."""
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        """Validate and set the unit price (must be finite and greater than zero)."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Price must be a valid number.")
        numeric_price = float(value)
        if not math.isfinite(numeric_price) or numeric_price <= 0:
            raise ValueError("Price must be a finite number greater than zero.")
        self._price = numeric_price

    @property
    def available(self) -> bool:
        """Return whether the item is currently available to order."""
        return self._available

    @available.setter
    def available(self, value: bool) -> None:
        """Validate and set availability status."""
        if not isinstance(value, bool):
            raise ValueError("Availability must be True or False.")
        self._available = value

    def to_dict(self) -> dict[str, Any]:
        """Serialize this MenuItem into a JSON-compatible dictionary."""
        return {
            "item_id": self._item_id,
            "name": self._name,
            "category": self._category,
            "price": self._price,
            "available": self._available,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MenuItem":
        """Reconstruct a MenuItem instance from a dictionary."""
        return cls(
            item_id=data["item_id"],
            name=data["name"],
            category=data["category"],
            price=data["price"],
            available=data.get("available", True),
        )
