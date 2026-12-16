"""Unit tests for CLI input validation and prompt flows."""

from contextlib import redirect_stdout
import io
import unittest
from unittest.mock import patch

from services import Menu, OrderManager
from ui.cli import (
    _add_item_to_order_flow,
    _add_items_loop,
    _update_price_flow,
    prompt_float,
)


class TestCLIValidation(unittest.TestCase):
    """Verify early CLI validation for item IDs and pending order selection."""

    def test_update_price_rejects_unknown_item_before_asking_price(self) -> None:
        menu = Menu()
        menu.add_item("Suya", "Grill", 2000.0)
        buffer = io.StringIO()

        # If price were prompted for unknown ID 999, mock inputs would run out.
        with patch("builtins.input", side_effect=["999", "0"]), redirect_stdout(buffer):
            _update_price_flow(menu)

        output = buffer.getvalue()
        self.assertIn("Menu item #999 was not found.", output)
        self.assertNotIn("Enter new price in Naira:", output)

    def test_add_items_rejects_unknown_item_before_asking_quantity(self) -> None:
        menu = Menu()
        menu.add_item("Masa", "Northern Dish", 1200.0)
        manager = OrderManager(menu=menu)
        order = manager.create_takeaway_order("Amina")
        buffer = io.StringIO()

        with patch("builtins.input", side_effect=["999", "0"]), redirect_stdout(buffer):
            _add_items_loop(menu, manager, order.order_id)

        output = buffer.getvalue()
        self.assertIn("Menu item #999 was not found.", output)
        self.assertNotIn("Quantity:", output)

    def test_non_pending_order_rejected_at_order_selection(self) -> None:
        menu = Menu()
        masa = menu.add_item("Masa", "Northern Dish", 1200.0)
        manager = OrderManager(menu=menu)
        order = manager.create_takeaway_order("Sadiq")
        manager.add_item_to_order(order.order_id, masa.item_id, 1)
        manager.complete_order(order.order_id)
        buffer = io.StringIO()

        with patch("builtins.input", side_effect=["1", "0"]), redirect_stdout(buffer):
            _add_item_to_order_flow(menu, manager)

        output = buffer.getvalue()
        self.assertIn("Order #1 is completed and cannot be modified.", output)
        self.assertNotIn("Enter Menu Item ID", output)

    def test_prompt_float_rejects_nan_and_inf(self) -> None:
        buffer = io.StringIO()
        with patch("builtins.input", side_effect=["nan", "inf", "2500"]), redirect_stdout(buffer):
            result = prompt_float("Price: ", greater_than_zero=True)

        self.assertEqual(result, 2500.0)
        self.assertIn("Please enter a valid finite number.", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
