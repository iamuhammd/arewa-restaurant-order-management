"""Unit tests for Menu, OrderManager, and SalesReport services."""

from datetime import date, datetime
import tempfile
import unittest

from models import Order, TakeawayOrder, WalkInOrder
from models.order_item import OrderItem
from services import Menu, OrderManager, SalesReport
from storage import JsonStorage


class TestServices(unittest.TestCase):
    """Verify business rules across Menu, OrderManager, and SalesReport."""

    def test_unavailable_item_blocked_and_price_snapshot_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = Menu(storage=storage)
            tuwo = menu.add_item("Tuwo Shinkafa", "Northern Dish", 2500.0)
            suya = menu.add_item("Suya", "Grill", 2000.0, available=False)

            manager = OrderManager.from_storage(menu, storage)
            self.assertEqual(manager.takeaway_packaging_fee, 200.0)
            order = manager.create_walk_in_order("Fatima", table_number=3)

            with self.assertRaises(ValueError):
                manager.add_item_to_order(order.order_id, suya.item_id, 1)

            with self.assertRaises(ValueError):
                manager.add_item_to_order(order.order_id, 999, 1)

            manager.add_item_to_order(order.order_id, tuwo.item_id, 2)
            # Change menu price after ordering; existing order must keep old total.
            menu.update_price(tuwo.item_id, 3000.0)
            self.assertEqual(order.calculate_total(), 5000.0)

    def test_order_id_persists_across_restarts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = Menu(storage=storage)
            menu.add_item("Zobo", "Drink", 700.0)

            manager_one = OrderManager.from_storage(menu, storage)
            first = manager_one.create_takeaway_order("Sadiq")
            second = manager_one.create_walk_in_order("Amina", table_number=1)
            self.assertEqual(first.order_id, 1)
            self.assertEqual(second.order_id, 2)

            # Simulate restarting the application with a fresh manager from disk.
            manager_two = OrderManager.from_storage(menu, storage)
            third = manager_two.create_takeaway_order("Musa")
            self.assertEqual(third.order_id, 3)

    def test_sales_and_popularity_count_completed_orders_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = Menu(storage=storage)
            jollof = menu.add_item("Jollof Rice", "Rice", 2500.0)
            fura = menu.add_item("Fura da Nono", "Drink", 1500.0)

            manager = OrderManager.from_storage(menu, storage)

            completed_walk_in = manager.create_walk_in_order("Amina", table_number=2)
            manager.add_item_to_order(completed_walk_in.order_id, jollof.item_id, 2)
            manager.complete_order(completed_walk_in.order_id)

            completed_takeaway = manager.create_takeaway_order("Bello")
            manager.add_item_to_order(completed_takeaway.order_id, fura.item_id, 3)
            manager.complete_order(completed_takeaway.order_id)

            pending_order = manager.create_walk_in_order("Khadija", table_number=4)
            manager.add_item_to_order(pending_order.order_id, fura.item_id, 10)

            cancelled_order = manager.create_takeaway_order("Umar")
            manager.add_item_to_order(cancelled_order.order_id, jollof.item_id, 5)
            manager.cancel_order(cancelled_order.order_id)

            report = SalesReport(manager)
            summary = report.daily_sales_summary(date.today())

            self.assertEqual(summary["total_orders"], 2)
            self.assertEqual(summary["walk_in_orders"], 1)
            self.assertEqual(summary["takeaway_orders"], 1)
            self.assertEqual(summary["packaging_fees"], 200.0)
            # 5000 (walk-in) + 4500 + 200 (takeaway) = 9700
            self.assertEqual(summary["total_revenue"], 9700.0)

            popular = report.popular_meals(date.today())
            self.assertEqual(popular[0]["item_name"], "Fura da Nono")
            self.assertEqual(popular[0]["quantity_sold"], 3)
            self.assertEqual(popular[1]["item_name"], "Jollof Rice")
            self.assertEqual(popular[1]["quantity_sold"], 2)
            self.assertEqual(len(manager.list_orders(status=Order.STATUS_PENDING)), 1)

    def test_daily_sales_for_given_date_filters_other_dates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = Menu(storage=storage)
            masa = menu.add_item("Masa", "Northern Dish", 1200.0)
            zobo = menu.add_item("Zobo", "Drink", 700.0)

            dec_15_order = WalkInOrder(
                order_id=1,
                customer_name="Amina",
                table_number=2,
                items=[OrderItem(masa.item_id, masa.name, masa.price, 2)],
                status=Order.STATUS_COMPLETED,
                created_at=datetime(2026, 12, 15, 14, 0, 0),
            )
            dec_16_order = TakeawayOrder(
                order_id=2,
                customer_name="Bello",
                items=[OrderItem(zobo.item_id, zobo.name, zobo.price, 3)],
                status=Order.STATUS_COMPLETED,
                created_at=datetime(2026, 12, 16, 10, 30, 0),
            )
            storage.save_orders_state([dec_15_order, dec_16_order], next_order_id=3)

            manager = OrderManager.from_storage(menu, storage)
            report = SalesReport(manager)

            dec_15_summary = report.daily_sales_summary(date(2026, 12, 15))
            self.assertEqual(dec_15_summary["date"], "2026-12-15")
            self.assertEqual(dec_15_summary["total_orders"], 1)
            self.assertEqual(dec_15_summary["walk_in_orders"], 1)
            self.assertEqual(dec_15_summary["takeaway_orders"], 0)
            self.assertEqual(dec_15_summary["total_revenue"], 2400.0)

            dec_16_summary = report.daily_sales_summary(date(2026, 12, 16))
            self.assertEqual(dec_16_summary["date"], "2026-12-16")
            self.assertEqual(dec_16_summary["total_orders"], 1)
            self.assertEqual(dec_16_summary["walk_in_orders"], 0)
            self.assertEqual(dec_16_summary["takeaway_orders"], 1)
            self.assertEqual(dec_16_summary["packaging_fees"], 200.0)
            self.assertEqual(dec_16_summary["total_revenue"], 2300.0)

    def test_daily_sales_counts_order_on_completion_date_not_creation_date(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = Menu(storage=storage)
            tuwo = menu.add_item("Tuwo Shinkafa", "Northern Dish", 2500.0)

            cross_day_order = WalkInOrder(
                order_id=1,
                customer_name="Fatima",
                table_number=1,
                items=[OrderItem(tuwo.item_id, tuwo.name, tuwo.price, 1)],
                status=Order.STATUS_COMPLETED,
                created_at=datetime(2026, 12, 15, 23, 30, 0),
                completed_at=datetime(2026, 12, 16, 8, 15, 0),
            )
            storage.save_orders_state([cross_day_order], next_order_id=2)

            manager = OrderManager.from_storage(menu, storage)
            report = SalesReport(manager)

            dec_15_summary = report.daily_sales_summary(date(2026, 12, 15))
            self.assertEqual(dec_15_summary["total_orders"], 0)
            self.assertEqual(dec_15_summary["total_revenue"], 0.0)

            dec_16_summary = report.daily_sales_summary(date(2026, 12, 16))
            self.assertEqual(dec_16_summary["total_orders"], 1)
            self.assertEqual(dec_16_summary["total_revenue"], 2500.0)


if __name__ == "__main__":
    unittest.main()
