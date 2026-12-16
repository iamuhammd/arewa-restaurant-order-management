"""OrderManager service coordinating order creation, updates, and persistence."""

from models.order import Order, TakeawayOrder, WalkInOrder
from models.order_item import OrderItem
from services.menu import Menu
from storage.json_storage import JsonStorage


class OrderManager:
    """Manages customer orders, enforces ordering rules, and persists order state."""

    def __init__(
        self,
        menu: Menu,
        storage: JsonStorage | None = None,
        orders: list[Order] | None = None,
        next_order_id: int = 1,
    ) -> None:
        """Initialize OrderManager with a Menu, optional storage, and existing orders."""
        if isinstance(next_order_id, bool) or not isinstance(next_order_id, int) or next_order_id < 1:
            raise ValueError("next_order_id must be a positive integer.")

        self._menu = menu
        self._storage = storage
        self._orders: dict[int, Order] = {}
        if orders is not None:
            for order in orders:
                if not isinstance(order, Order):
                    raise ValueError("All orders must be Order instances.")
                self._orders[order.order_id] = order

        max_id = max(self._orders.keys(), default=0)
        self._next_order_id = max(next_order_id, max_id + 1)

    @classmethod
    def from_storage(cls, menu: Menu, storage: JsonStorage) -> "OrderManager":
        """Create an OrderManager preloaded from JsonStorage."""
        orders, next_order_id = storage.load_orders_state()
        return cls(
            menu=menu,
            storage=storage,
            orders=orders,
            next_order_id=next_order_id,
        )

    @property
    def next_order_id(self) -> int:
        """Return the next auto-incrementing order ID."""
        return self._next_order_id

    @property
    def takeaway_packaging_fee(self) -> float:
        """Return the default packaging fee for takeaway orders."""
        return TakeawayOrder.PACKAGING_FEE

    def save(self) -> None:
        """Persist orders and the next_order_id counter if storage is configured."""
        if self._storage is not None:
            self._storage.save_orders_state(self.list_orders(), self._next_order_id)

    def create_walk_in_order(
        self,
        customer_name: str,
        table_number: int = 1,
    ) -> WalkInOrder:
        """Create and persist a new pending WalkInOrder."""
        order = WalkInOrder(
            order_id=self._next_order_id,
            customer_name=customer_name,
            table_number=table_number,
        )
        self._orders[order.order_id] = order
        self._next_order_id += 1
        self.save()
        return order

    def create_takeaway_order(self, customer_name: str) -> TakeawayOrder:
        """Create and persist a new pending TakeawayOrder."""
        order = TakeawayOrder(
            order_id=self._next_order_id,
            customer_name=customer_name,
        )
        self._orders[order.order_id] = order
        self._next_order_id += 1
        self.save()
        return order

    def get_order(self, order_id: int) -> Order:
        """Return an Order by ID or raise ValueError if not found."""
        if order_id not in self._orders:
            raise ValueError(f"Order #{order_id} was not found.")
        return self._orders[order_id]

    def list_orders(self, status: str | None = None) -> list[Order]:
        """Return orders sorted by order_id, optionally filtered by status."""
        if status is not None and status not in Order.VALID_STATUSES:
            raise ValueError(f"Invalid status filter: {status!r}")

        all_orders = [self._orders[key] for key in sorted(self._orders)]
        if status is None:
            return all_orders
        return [order for order in all_orders if order.status == status]

    def add_item_to_order(
        self,
        order_id: int,
        item_id: int,
        quantity: int,
    ) -> OrderItem:
        """Add an available menu item to a pending order using a price snapshot."""
        order = self.get_order(order_id)
        if order.status != Order.STATUS_PENDING:
            raise ValueError("Items can only be added to pending orders.")

        menu_item = self._menu.get_item(item_id)
        if not menu_item.available:
            raise ValueError(
                f"'{menu_item.name}' is currently unavailable and cannot be ordered."
            )

        order_item = OrderItem(
            item_id=menu_item.item_id,
            item_name=menu_item.name,
            unit_price=menu_item.price,
            quantity=quantity,
        )
        order.add_item(order_item)
        self.save()
        return order_item

    def remove_item_from_order(self, order_id: int, item_id: int) -> None:
        """Remove a menu item from a pending order and persist the change."""
        order = self.get_order(order_id)
        removed = order.remove_item(item_id)
        if not removed:
            raise ValueError(f"Item #{item_id} is not in Order #{order_id}.")
        self.save()

    def complete_order(self, order_id: int) -> Order:
        """Mark a pending non-empty order as completed and save."""
        order = self.get_order(order_id)
        order.mark_completed()
        self.save()
        return order

    def cancel_order(self, order_id: int) -> Order:
        """Mark a pending order as cancelled and save."""
        order = self.get_order(order_id)
        order.mark_cancelled()
        self.save()
        return order
