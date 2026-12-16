"""JSON file persistence for menu and order data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

from models.order import Order

if TYPE_CHECKING:
    from services.menu import Menu


class JsonStorage:
    """Handles reading and writing Menu and Order objects as JSON files."""

    def __init__(self, data_dir: str | Path = "data") -> None:
        """Initialize storage paths inside the configured data directory."""
        self._data_dir = Path(data_dir)
        self._menu_file = self._data_dir / "menu.json"
        self._orders_file = self._data_dir / "orders.json"

    @property
    def data_dir(self) -> Path:
        """Return the directory path where JSON files are stored."""
        return self._data_dir

    def _backup_corrupt_file(self, file_path: Path) -> None:
        """Rename a corrupt JSON file to <name>.bak so data is not lost."""
        if not file_path.exists():
            return
        backup_path = file_path.with_name(f"{file_path.name}.bak")
        try:
            file_path.replace(backup_path)
        except OSError:
            pass

    def _read_json(self, file_path: Path) -> dict[str, Any] | None:
        """Read a JSON object from disk, backing up and returning None if corrupt."""
        if not file_path.exists():
            return None
        try:
            with file_path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
        except (OSError, json.JSONDecodeError):
            self._backup_corrupt_file(file_path)
            return None

        if not isinstance(payload, dict):
            self._backup_corrupt_file(file_path)
            return None
        return payload

    def _write_json(self, file_path: Path, payload: dict[str, Any]) -> None:
        """Write a dictionary to disk as formatted UTF-8 JSON."""
        self._data_dir.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)

    def load_menu(self) -> Menu:
        """Load the Menu from JSON, falling back to an empty Menu if missing or corrupt."""
        from services.menu import Menu

        payload = self._read_json(self._menu_file)
        if payload is None:
            return Menu(storage=self)

        try:
            return Menu.from_dict(payload, storage=self)
        except (AttributeError, KeyError, TypeError, ValueError):
            self._backup_corrupt_file(self._menu_file)
            return Menu(storage=self)

    def save_menu(self, menu: Menu) -> None:
        """Persist the Menu and its items to menu.json."""
        self._write_json(self._menu_file, menu.to_dict())

    def load_orders_state(self) -> tuple[list[Order], int]:
        """Load Order objects and the persisted next_order_id counter."""
        payload = self._read_json(self._orders_file)
        if payload is None:
            return [], 1

        raw_orders = payload.get("orders")
        raw_next_id = payload.get("next_order_id", 1)
        if not isinstance(raw_orders, list):
            self._backup_corrupt_file(self._orders_file)
            return [], 1
        if isinstance(raw_next_id, bool) or not isinstance(raw_next_id, int) or raw_next_id < 1:
            self._backup_corrupt_file(self._orders_file)
            return [], 1

        try:
            orders = [Order.from_dict(entry) for entry in raw_orders]
        except (AttributeError, KeyError, TypeError, ValueError):
            self._backup_corrupt_file(self._orders_file)
            return [], 1

        max_existing_id = max((order.order_id for order in orders), default=0)
        next_order_id = max(raw_next_id, max_existing_id + 1)
        return orders, next_order_id

    def save_orders_state(self, orders: list[Order], next_order_id: int) -> None:
        """Persist all Order objects and the next_order_id counter to orders.json."""
        payload = {
            "next_order_id": next_order_id,
            "orders": [order.to_dict() for order in orders],
        }
        self._write_json(self._orders_file, payload)
