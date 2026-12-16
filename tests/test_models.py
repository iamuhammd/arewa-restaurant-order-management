"""Unit tests for domain models: MenuItem, OrderItem, Order, WalkInOrder, TakeawayOrder."""

from datetime import datetime
import unittest

from models import MenuItem, Order, OrderItem, TakeawayOrder, WalkInOrder


class TestMenuItem(unittest.TestCase):
    """Verify encapsulation and validation on MenuItem."""

    def test_valid_menu_item_and_round_trip(self) -> None:
        item = MenuItem(1, "Tuwo Shinkafa", "Northern Dish", 2500.0, True)
        self.assertEqual(item.item_id, 1)
        self.assertEqual(item.name, "Tuwo Shinkafa")
        self.assertEqual(item.price, 2500.0)
        self.assertTrue(item.available)

        restored = MenuItem.from_dict(item.to_dict())
        self.assertIsInstance(restored, MenuItem)
        self.assertEqual(restored.to_dict(), item.to_dict())

    def test_rejects_invalid_price_and_empty_name(self) -> None:
        with self.assertRaises(ValueError):
            MenuItem(1, "Suya", "Grill", 0)
        with self.assertRaises(ValueError):
            MenuItem(1, "Suya", "Grill", -500)
        with self.assertRaises(ValueError):
            MenuItem(1, "   ", "Grill", 1000)

        item = MenuItem(1, "Suya", "Grill", 2000)
        with self.assertRaises(ValueError):
            item.price = -100
        with self.assertRaises(ValueError):
            item.price = float("nan")
        with self.assertRaises(ValueError):
            item.price = float("inf")


class TestOrderItem(unittest.TestCase):
    """Verify quantity validation and price snapshot behavior on OrderItem."""

    def test_rejects_quantity_less_than_one(self) -> None:
        with self.assertRaises(ValueError):
            OrderItem(1, "Masa", 1200.0, 0)
        with self.assertRaises(ValueError):
            OrderItem(1, "Masa", 1200.0, -2)

    def test_rejects_non_finite_unit_price(self) -> None:
        with self.assertRaises(ValueError):
            OrderItem(1, "Masa", float("nan"), 1)
        with self.assertRaises(ValueError):
            OrderItem(1, "Masa", float("inf"), 1)

    def test_price_snapshot_independent_of_menu_item_changes(self) -> None:
        menu_item = MenuItem(1, "Dambu Nama", "Northern Dish", 3000.0)
        order_item = OrderItem(
            item_id=menu_item.item_id,
            item_name=menu_item.name,
            unit_price=menu_item.price,
            quantity=2,
        )
        # Later price increase on MenuItem must not alter the snapshot.
        menu_item.price = 4500.0
        self.assertEqual(order_item.unit_price, 3000.0)
        self.assertEqual(order_item.calculate_line_total(), 6000.0)


class TestOrderHierarchy(unittest.TestCase):
    """Verify inheritance, polymorphism, validation, and serialization for Orders."""

    def test_rejects_empty_customer_name_and_direct_order_instantiation(self) -> None:
        with self.assertRaises(TypeError):
            Order(1, "Amina")  # type: ignore[abstract]
        with self.assertRaises(ValueError):
            WalkInOrder(1, "   ", table_number=2)

    def test_polymorphic_calculate_total(self) -> None:
        walk_in = WalkInOrder(1, "Amina", table_number=3)
        walk_in.add_item(OrderItem(1, "Jollof Rice", 2500.0, 2))

        takeaway = TakeawayOrder(2, "Sadiq")
        takeaway.add_item(OrderItem(1, "Jollof Rice", 2500.0, 2))

        self.assertEqual(walk_in.calculate_subtotal(), 5000.0)
        self.assertEqual(walk_in.calculate_total(), 5000.0)
        self.assertEqual(walk_in.packaging_fee, 0.0)
        self.assertEqual(walk_in.type_label, "Walk-In (Table 3)")
        self.assertEqual(takeaway.calculate_subtotal(), 5000.0)
        self.assertEqual(takeaway.calculate_total(), 5200.0)
        self.assertEqual(takeaway.packaging_fee, 200.0)
        self.assertEqual(takeaway.type_label, "Takeaway")

    def test_order_serialization_rebuilds_concrete_subclasses(self) -> None:
        timestamp = datetime(2026, 12, 16, 12, 30, 0)
        walk_in = WalkInOrder(1, "Musa", table_number=5, created_at=timestamp)
        walk_in.add_item(OrderItem(2, "Zobo", 700.0, 3))
        walk_in.mark_completed()

        takeaway = TakeawayOrder(2, "Zainab", created_at=timestamp)
        takeaway.add_item(OrderItem(3, "Kilishi", 3500.0, 1))

        restored_walk_in = Order.from_dict(walk_in.to_dict())
        restored_takeaway = Order.from_dict(takeaway.to_dict())

        self.assertIsInstance(restored_walk_in, WalkInOrder)
        self.assertIsInstance(restored_takeaway, TakeawayOrder)
        self.assertEqual(restored_walk_in.calculate_total(), 2100.0)
        self.assertEqual(restored_takeaway.calculate_total(), 3700.0)
        self.assertEqual(restored_walk_in.created_at, timestamp)
        self.assertIsNotNone(restored_walk_in.completed_at)
        self.assertEqual(restored_walk_in.completed_at, walk_in.completed_at)
        self.assertIsNone(restored_takeaway.completed_at)

    def test_old_order_without_completed_at_loads_cleanly(self) -> None:
        legacy_walk_in = {
            "order_id": 1,
            "order_type": "walk_in",
            "customer_name": "Amina",
            "table_number": 2,
            "status": "completed",
            "created_at": "2026-12-15T12:00:00",
            "items": [
                {
                    "item_id": 1,
                    "item_name": "Masa",
                    "unit_price": 1200.0,
                    "quantity": 2,
                }
            ],
        }
        legacy_takeaway = {
            "order_id": 2,
            "order_type": "takeaway",
            "customer_name": "Sadiq",
            "packaging_fee": 200.0,
            "status": "pending",
            "created_at": "2026-12-15T13:00:00",
            "items": [],
        }

        restored_walk_in = Order.from_dict(legacy_walk_in)
        restored_takeaway = Order.from_dict(legacy_takeaway)

        self.assertIsNone(restored_walk_in.completed_at)
        self.assertIsNone(restored_takeaway.completed_at)
        self.assertEqual(restored_walk_in.calculate_total(), 2400.0)
        self.assertEqual(restored_takeaway.calculate_total(), 200.0)

    def test_rejects_non_finite_takeaway_fee(self) -> None:
        with self.assertRaises(ValueError):
            TakeawayOrder(1, "Amina", packaging_fee=float("nan"))
        with self.assertRaises(ValueError):
            TakeawayOrder(1, "Amina", packaging_fee=float("inf"))


if __name__ == "__main__":
    unittest.main()
