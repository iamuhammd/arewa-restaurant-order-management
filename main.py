"""Application entry point for the Arewa Restaurant Order Management CLI."""

import sys

from services import OrderManager, SalesReport
from storage import JsonStorage
from ui import run_cli

STARTER_MENU: list[tuple[str, str, float]] = [
    ("Tuwo Shinkafa with Miyan Kuka", "Northern Dish", 2500.0),
    ("Tuwo Masara with Miyan Taushe", "Northern Dish", 2200.0),
    ("Dambu Nama", "Northern Dish", 3000.0),
    ("Masa", "Northern Dish", 1200.0),
    ("Waina", "Northern Dish", 1200.0),
    ("Suya", "Grill", 2000.0),
    ("Kilishi", "Grill", 3500.0),
    ("Fura da Nono", "Drink", 1500.0),
    ("Kunun Zaki", "Drink", 800.0),
    ("Zobo", "Drink", 700.0),
    ("Jollof Rice", "Rice", 2500.0),
    ("Fried Rice", "Rice", 2800.0),
    ("Pounded Yam with Egusi", "Swallow", 3500.0),
]


def main() -> None:
    """Initialize storage, seed starter menu on first run, and launch the CLI."""
    # Ensure Naira symbol (₦) prints cleanly on Windows consoles.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    storage = JsonStorage("data")
    menu = storage.load_menu()
    menu.seed_defaults(STARTER_MENU)

    order_manager = OrderManager.from_storage(menu, storage)
    sales_report = SalesReport(order_manager)

    try:
        run_cli(menu=menu, order_manager=order_manager, sales_report=sales_report)
    except (KeyboardInterrupt, EOFError):
        print("\nExiting Arewa Restaurant Order Management System.")


if __name__ == "__main__":
    main()
