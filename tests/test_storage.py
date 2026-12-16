"""Unit tests for JsonStorage persistence and corrupt/missing file recovery."""

from pathlib import Path
import tempfile
import unittest

from models import TakeawayOrder, WalkInOrder
from models.order_item import OrderItem
from services import Menu
from storage import JsonStorage


class TestJsonStorage(unittest.TestCase):
    """Verify JSON round-trips and safe fallbacks on missing or corrupt files."""

    def test_missing_files_return_safe_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = storage.load_menu()
            orders, next_order_id = storage.load_orders_state()

            self.assertEqual(menu.list_all_items(), [])
            self.assertEqual(orders, [])
            self.assertEqual(next_order_id, 1)

    def test_corrupt_json_files_do_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir)
            (data_dir / "menu.json").write_text("{bad json", encoding="utf-8")
            (data_dir / "orders.json").write_text("not-even-json", encoding="utf-8")

            storage = JsonStorage(data_dir)
            menu = storage.load_menu()
            orders, next_order_id = storage.load_orders_state()

            self.assertEqual(menu.list_all_items(), [])
            self.assertEqual(orders, [])
            self.assertEqual(next_order_id, 1)
            self.assertTrue((data_dir / "menu.json.bak").exists())
            self.assertTrue((data_dir / "orders.json.bak").exists())

    def test_null_entry_in_json_list_does_not_crash_and_backs_up_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir)
            (data_dir / "menu.json").write_text('{"items": [null]}', encoding="utf-8")
            (data_dir / "orders.json").write_text(
                '{"next_order_id": 2, "orders": [null]}',
                encoding="utf-8",
            )

            storage = JsonStorage(data_dir)
            menu = storage.load_menu()
            orders, next_order_id = storage.load_orders_state()

            self.assertEqual(menu.list_all_items(), [])
            self.assertEqual(orders, [])
            self.assertEqual(next_order_id, 1)
            self.assertTrue((data_dir / "menu.json.bak").exists())
            self.assertTrue((data_dir / "orders.json.bak").exists())

    def test_corrupt_menu_is_backed_up_before_seed_defaults_overwrites(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir)
            menu_file = data_dir / "menu.json"
            menu_file.write_text("{corrupt", encoding="utf-8")

            storage = JsonStorage(data_dir)
            menu = storage.load_menu()
            menu.seed_defaults([("Masa", "Northern Dish", 1200.0)])

            backup_file = data_dir / "menu.json.bak"
            self.assertTrue(backup_file.exists())
            self.assertEqual(backup_file.read_text(encoding="utf-8"), "{corrupt")
            self.assertEqual(len(storage.load_menu().list_all_items()), 1)

    def test_save_and_reload_reconstructs_objects(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonStorage(tmpdir)
            menu = Menu(storage=storage)
            item = menu.add_item("Kilishi", "Grill", 3500.0)

            walk_in = WalkInOrder(1, "Amina", table_number=2)
            walk_in.add_item(OrderItem(item.item_id, item.name, item.price, 1))
            takeaway = TakeawayOrder(2, "Bello")
            takeaway.add_item(OrderItem(item.item_id, item.name, item.price, 2))

            storage.save_orders_state([walk_in, takeaway], next_order_id=3)

            reloaded_menu = storage.load_menu()
            reloaded_orders, next_order_id = storage.load_orders_state()

            self.assertEqual(len(reloaded_menu.list_all_items()), 1)
            self.assertEqual(reloaded_menu.get_item(1).name, "Kilishi")
            self.assertEqual(next_order_id, 3)
            self.assertIsInstance(reloaded_orders[0], WalkInOrder)
            self.assertIsInstance(reloaded_orders[1], TakeawayOrder)
            self.assertEqual(reloaded_orders[1].calculate_total(), 7200.0)


if __name__ == "__main__":
    unittest.main()
