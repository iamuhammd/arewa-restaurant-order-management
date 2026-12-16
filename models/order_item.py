"""OrderItem domain model representing a line item within a customer order."""

import math
from typing import Any


class OrderItem:
    """Represents a menu item and quantity inside an order with a price snapshot."""

    def __init__(
        self,
        item_id: int,
        item_name: str,
        unit_price: float,
        quantity: int,
    ) -> None:
        """Initialize an OrderItem, snapshotting unit_price at order time."""
        if isinstance(item_id, bool) or not isinstance(item_id, int) or item_id < 1:
            raise ValueError("Item ID must be a positive integer.")
        if not isinstance(item_name, str) or not item_name.strip():
            raise ValueError("Item name cannot be empty.")
        if isinstance(unit_price, bool) or not isinstance(unit_price, (int, float)):
            raise ValueError("Unit price must be a valid number.")
        numeric_price = float(unit_price)
        if not math.isfinite(numeric_price) or numeric_price <= 0:
            raise ValueError("Unit price must be a finite number greater than zero.")

        self._item_id = item_id
        self._item_name = item_name.strip()
        # Snapshot price so future menu updates do not change past orders.
        self._unit_price = numeric_price
        self.quantity = quantity

    @property
    def item_id(self) -> int:
        """Return the referenced menu item ID."""
        return self._item_id

    @property
    def item_name(self) -> str:
        """Return the snapshotted item name."""
        return self._item_name

    @property
    def unit_price(self) -> float:
        """Return the snapshotted unit price in Naira."""
        return self._unit_price

    @property
    def quantity(self) -> int:
        """Return the ordered quantity."""
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        """Validate and set the ordered quantity (must be at least 1)."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Quantity must be a whole number.")
        if value < 1:
            raise ValueError("Quantity must be at least 1.")
        self._quantity = value

    def calculate_line_total(self) -> float:
        """Return the total price for this line item."""
        return self._unit_price * self._quantity

    def to_dict(self) -> dict[str, Any]:
        """Serialize this OrderItem into a JSON-compatible dictionary."""
        return {
            "item_id": self._item_id,
            "item_name": self._item_name,
            "unit_price": self._unit_price,
            "quantity": self._quantity,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "OrderItem":
        """Reconstruct an OrderItem instance from a dictionary."""
        return cls(
            item_id=data["item_id"],
            item_name=data["item_name"],
            unit_price=data["unit_price"],
            quantity=data["quantity"],
        )
