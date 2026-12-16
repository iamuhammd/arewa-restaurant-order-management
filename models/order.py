"""Order inheritance hierarchy: Order (base), WalkInOrder, and TakeawayOrder."""

from abc import ABC, abstractmethod
from datetime import datetime
import math
from typing import Any

from models.order_item import OrderItem


class Order(ABC):
    """Abstract base class representing a customer order."""

    STATUS_PENDING = "pending"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    VALID_STATUSES = (STATUS_PENDING, STATUS_COMPLETED, STATUS_CANCELLED)

    def __init__(
        self,
        order_id: int,
        customer_name: str,
        items: list[OrderItem] | None = None,
        status: str = STATUS_PENDING,
        created_at: datetime | None = None,
        completed_at: datetime | None = None,
    ) -> None:
        """Initialize an Order with a unique ID, customer name, items, and timestamps."""
        if isinstance(order_id, bool) or not isinstance(order_id, int) or order_id < 1:
            raise ValueError("Order ID must be a positive integer.")

        self._order_id = order_id
        self.customer_name = customer_name
        self._items: list[OrderItem] = []
        if items is not None:
            for item in items:
                if not isinstance(item, OrderItem):
                    raise ValueError("All order entries must be OrderItem instances.")
                self._items.append(item)

        self.status = status
        if created_at is None:
            self._created_at = datetime.now()
        elif isinstance(created_at, datetime):
            self._created_at = created_at
        else:
            raise ValueError("created_at must be a datetime instance.")

        if completed_at is None:
            self._completed_at: datetime | None = None
        elif isinstance(completed_at, datetime):
            self._completed_at = completed_at
        else:
            raise ValueError("completed_at must be a datetime instance or None.")

    @property
    def order_id(self) -> int:
        """Return the unique order identifier."""
        return self._order_id

    @property
    def customer_name(self) -> str:
        """Return the customer name."""
        return self._customer_name

    @customer_name.setter
    def customer_name(self, value: str) -> None:
        """Validate and set the customer name."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Customer name cannot be empty.")
        self._customer_name = value.strip()

    @property
    def items(self) -> list[OrderItem]:
        """Return a shallow copy of the order items to protect internal state."""
        return list(self._items)

    @property
    def status(self) -> str:
        """Return the current order status."""
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        """Validate and set the order status."""
        if value not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid order status '{value}'. Must be one of {self.VALID_STATUSES}."
            )
        self._status = value

    @property
    def created_at(self) -> datetime:
        """Return the datetime timestamp when the order was created."""
        return self._created_at

    @property
    def completed_at(self) -> datetime | None:
        """Return the datetime timestamp when the order was completed, if any."""
        return self._completed_at

    @property
    @abstractmethod
    def order_type(self) -> str:
        """Return the order type identifier string."""

    @property
    @abstractmethod
    def type_label(self) -> str:
        """Return a human-readable label describing the order type."""

    @property
    def packaging_fee(self) -> float:
        """Return the packaging fee for this order (0.0 by default)."""
        return 0.0

    def add_item(self, order_item: OrderItem) -> None:
        """Add an OrderItem to a pending order, merging matching ID and price."""
        if self._status != self.STATUS_PENDING:
            raise ValueError("Only pending orders can be modified.")
        if not isinstance(order_item, OrderItem):
            raise ValueError("order_item must be an OrderItem instance.")

        for existing in self._items:
            if (
                existing.item_id == order_item.item_id
                and existing.unit_price == order_item.unit_price
            ):
                existing.quantity += order_item.quantity
                return

        self._items.append(order_item)

    def remove_item(self, item_id: int) -> bool:
        """Remove an item by menu item ID from a pending order."""
        if self._status != self.STATUS_PENDING:
            raise ValueError("Only pending orders can be modified.")

        for index, item in enumerate(self._items):
            if item.item_id == item_id:
                self._items.pop(index)
                return True
        return False

    def calculate_subtotal(self) -> float:
        """Return the sum of all item line totals before any order-type fees."""
        return sum(item.calculate_line_total() for item in self._items)

    @abstractmethod
    def calculate_total(self) -> float:
        """Calculate the final order bill in Naira."""

    def mark_completed(self) -> None:
        """Mark a pending non-empty order as completed."""
        if self._status == self.STATUS_CANCELLED:
            raise ValueError("Cannot complete a cancelled order.")
        if self._status == self.STATUS_COMPLETED:
            raise ValueError("Order is already completed.")
        if not self._items:
            raise ValueError("Cannot complete an order with no items.")
        self._status = self.STATUS_COMPLETED
        self._completed_at = datetime.now()

    def mark_cancelled(self) -> None:
        """Mark a pending order as cancelled."""
        if self._status == self.STATUS_COMPLETED:
            raise ValueError("Cannot cancel a completed order.")
        if self._status == self.STATUS_CANCELLED:
            raise ValueError("Order is already cancelled.")
        self._status = self.STATUS_CANCELLED

    def to_dict(self) -> dict[str, Any]:
        """Serialize common order fields into a JSON-compatible dictionary."""
        return {
            "order_id": self._order_id,
            "order_type": self.order_type,
            "customer_name": self._customer_name,
            "status": self._status,
            "created_at": self._created_at.isoformat(),
            "completed_at": (
                self._completed_at.isoformat() if self._completed_at is not None else None
            ),
            "items": [item.to_dict() for item in self._items],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Order":
        """Reconstruct a WalkInOrder or TakeawayOrder from a dictionary."""
        order_type = data.get("order_type")
        if order_type == "walk_in":
            return WalkInOrder.from_dict(data)
        if order_type == "takeaway":
            return TakeawayOrder.from_dict(data)
        raise ValueError(f"Unknown order_type: {order_type!r}")


class WalkInOrder(Order):
    """Represents a dine-in order placed by a walk-in customer."""

    def __init__(
        self,
        order_id: int,
        customer_name: str,
        table_number: int = 1,
        items: list[OrderItem] | None = None,
        status: str = Order.STATUS_PENDING,
        created_at: datetime | None = None,
        completed_at: datetime | None = None,
    ) -> None:
        """Initialize a WalkInOrder with a validated table number."""
        super().__init__(
            order_id=order_id,
            customer_name=customer_name,
            items=items,
            status=status,
            created_at=created_at,
            completed_at=completed_at,
        )
        self.table_number = table_number

    @property
    def table_number(self) -> int:
        """Return the dining table number."""
        return self._table_number

    @table_number.setter
    def table_number(self, value: int) -> None:
        """Validate and set the dining table number."""
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError("Table number must be a positive integer.")
        self._table_number = value

    @property
    def order_type(self) -> str:
        """Return the walk-in order type key."""
        return "walk_in"

    @property
    def type_label(self) -> str:
        """Return a human-readable label for a walk-in order."""
        return f"Walk-In (Table {self._table_number})"

    def calculate_total(self) -> float:
        """Return the bill total for a walk-in order (no packaging fee)."""
        return self.calculate_subtotal()

    def to_dict(self) -> dict[str, Any]:
        """Serialize this WalkInOrder to a dictionary."""
        data = super().to_dict()
        data["table_number"] = self._table_number
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WalkInOrder":
        """Reconstruct a WalkInOrder from a dictionary."""
        items = [OrderItem.from_dict(entry) for entry in data.get("items", [])]
        created_at = datetime.fromisoformat(data["created_at"])
        raw_completed_at = data.get("completed_at")
        completed_at = (
            datetime.fromisoformat(raw_completed_at)
            if raw_completed_at is not None
            else None
        )
        return cls(
            order_id=data["order_id"],
            customer_name=data["customer_name"],
            table_number=data.get("table_number", 1),
            items=items,
            status=data.get("status", Order.STATUS_PENDING),
            created_at=created_at,
            completed_at=completed_at,
        )


class TakeawayOrder(Order):
    """Represents a packaged takeaway order with a fixed packaging fee."""

    PACKAGING_FEE: float = 200.0

    def __init__(
        self,
        order_id: int,
        customer_name: str,
        packaging_fee: float | None = None,
        items: list[OrderItem] | None = None,
        status: str = Order.STATUS_PENDING,
        created_at: datetime | None = None,
        completed_at: datetime | None = None,
    ) -> None:
        """Initialize a TakeawayOrder with the packaging fee (default ₦200.00)."""
        super().__init__(
            order_id=order_id,
            customer_name=customer_name,
            items=items,
            status=status,
            created_at=created_at,
            completed_at=completed_at,
        )
        fee = self.PACKAGING_FEE if packaging_fee is None else packaging_fee
        if isinstance(fee, bool) or not isinstance(fee, (int, float)):
            raise ValueError("Packaging fee must be a valid number.")
        numeric_fee = float(fee)
        if not math.isfinite(numeric_fee) or numeric_fee < 0:
            raise ValueError("Packaging fee must be a finite non-negative number.")
        self._packaging_fee = numeric_fee

    @property
    def packaging_fee(self) -> float:
        """Return the takeaway packaging fee in Naira."""
        return self._packaging_fee

    @property
    def order_type(self) -> str:
        """Return the takeaway order type key."""
        return "takeaway"

    @property
    def type_label(self) -> str:
        """Return a human-readable label for a takeaway order."""
        return "Takeaway"

    def calculate_total(self) -> float:
        """Return the bill total including the takeaway packaging fee."""
        return self.calculate_subtotal() + self.packaging_fee

    def to_dict(self) -> dict[str, Any]:
        """Serialize this TakeawayOrder to a dictionary."""
        data = super().to_dict()
        data["packaging_fee"] = self._packaging_fee
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TakeawayOrder":
        """Reconstruct a TakeawayOrder from a dictionary."""
        items = [OrderItem.from_dict(entry) for entry in data.get("items", [])]
        created_at = datetime.fromisoformat(data["created_at"])
        raw_completed_at = data.get("completed_at")
        completed_at = (
            datetime.fromisoformat(raw_completed_at)
            if raw_completed_at is not None
            else None
        )
        return cls(
            order_id=data["order_id"],
            customer_name=data["customer_name"],
            packaging_fee=data.get("packaging_fee", cls.PACKAGING_FEE),
            items=items,
            status=data.get("status", Order.STATUS_PENDING),
            created_at=created_at,
            completed_at=completed_at,
        )
