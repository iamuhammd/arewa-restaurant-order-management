"""Menu manager handling catalog items, prices, and availability."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from models.menu_item import MenuItem

if TYPE_CHECKING:
    from storage.json_storage import JsonStorage


class Menu:
    """Manages the restaurant's collection of MenuItem objects."""

    def __init__(
        self,
        items: list[MenuItem] | None = None,
        next_item_id: int = 1,
        storage: JsonStorage | None = None,
    ) -> None:
        """Initialize the Menu catalog and optional JSON storage."""
        if isinstance(next_item_id, bool) or not isinstance(next_item_id, int) or next_item_id < 1:
            raise ValueError("next_item_id must be a positive integer.")

        self._items: dict[int, MenuItem] = {}
        if items is not None:
            for item in items:
                if not isinstance(item, MenuItem):
                    raise ValueError("All menu entries must be MenuItem instances.")
                self._items[item.item_id] = item

        max_id = max(self._items.keys(), default=0)
        self._next_item_id = max(next_item_id, max_id + 1)
        self._storage = storage

    def attach_storage(self, storage: JsonStorage) -> None:
        """Attach a JsonStorage instance for automatic menu persistence."""
        self._storage = storage

    def save(self) -> None:
        """Persist the current menu if storage is attached."""
        if self._storage is not None:
            self._storage.save_menu(self)

    def add_item(
        self,
        name: str,
        category: str,
        price: float,
        available: bool = True,
    ) -> MenuItem:
        """Create and add a new MenuItem, assigning the next item ID."""
        item = MenuItem(
            item_id=self._next_item_id,
            name=name,
            category=category,
            price=price,
            available=available,
        )
        self._items[item.item_id] = item
        self._next_item_id += 1
        self.save()
        return item

    def get_item(self, item_id: int) -> MenuItem:
        """Return the MenuItem with the given ID or raise ValueError if missing."""
        if item_id not in self._items:
            raise ValueError(f"Menu item #{item_id} was not found.")
        return self._items[item_id]

    def list_all_items(self) -> list[MenuItem]:
        """Return all menu items sorted by item_id."""
        return [self._items[key] for key in sorted(self._items)]

    def list_available_items(self) -> list[MenuItem]:
        """Return only menu items currently marked available."""
        return [item for item in self.list_all_items() if item.available]

    def update_price(self, item_id: int, new_price: float) -> MenuItem:
        """Update an existing menu item's price and persist the change."""
        item = self.get_item(item_id)
        item.price = new_price
        self.save()
        return item

    def set_availability(self, item_id: int, available: bool) -> MenuItem:
        """Set a menu item's availability flag and persist the change."""
        item = self.get_item(item_id)
        item.available = available
        self.save()
        return item

    def seed_defaults(self, starter_items: list[tuple[str, str, float]]) -> None:
        """Populate starter menu items only if the menu is currently empty."""
        if self._items:
            return
        for name, category, price in starter_items:
            item = MenuItem(
                item_id=self._next_item_id,
                name=name,
                category=category,
                price=price,
                available=True,
            )
            self._items[item.item_id] = item
            self._next_item_id += 1
        self.save()

    def to_dict(self) -> dict[str, Any]:
        """Serialize the Menu catalog to a JSON-compatible dictionary."""
        return {
            "next_item_id": self._next_item_id,
            "items": [item.to_dict() for item in self.list_all_items()],
        }

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
        storage: JsonStorage | None = None,
    ) -> "Menu":
        """Reconstruct a Menu instance from a dictionary."""
        raw_items = data.get("items", [])
        if not isinstance(raw_items, list):
            raise ValueError("Menu 'items' must be a list.")
        items = [MenuItem.from_dict(entry) for entry in raw_items]
        next_item_id = data.get("next_item_id", 1)
        return cls(items=items, next_item_id=next_item_id, storage=storage)
