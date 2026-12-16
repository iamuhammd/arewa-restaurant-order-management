# Arewa Restaurant Order Management System

This is a Python Object-Oriented Programming (OOP) command-line app built for **Arewa Restaurant**, a Nigerian restaurant serving Northern Nigerian dishes alongside popular rice meals, grills, swallows, and drinks. It handles both walk-in and takeaway orders, keeps track of item availability and prices, and calculates daily sales and popular meals from saved JSON records.

### Problems Solved

| Problem from the Brief | Feature That Solves It | Class(es) |
|---|---|---|
| Difficulty tracking available menu items | Every dish has an availability flag that can be toggled on or off, and unavailable dishes cannot be ordered. | `MenuItem`, `Menu` |
| Errors when calculating customer bills | Each order item copies the price when ordered, and bills are calculated automatically including the ₦200.00 takeaway fee. | `OrderItem`, `Order`, `WalkInOrder`, `TakeawayOrder` |
| Difficulty managing multiple customer orders | Every order gets a unique ID that survives restarts and tracks its own `pending`, `completed`, or `cancelled` status. | `OrderManager`, `Order`, `JsonStorage` |
| Difficulty identifying popular meals | Completed orders are grouped by dish and sorted by quantity sold and revenue. | `SalesReport` |
| Difficulty monitoring daily sales | Daily reports count only completed orders for a chosen date and break down walk-in orders, takeaway orders, packaging fees, and total revenue. | `SalesReport`, `Order` |

---

## Requirements and How to Run

- **Python version**: Python 3.10 or newer (uses only the Python standard library; no `pip install` needed).
- **Run command**:

```bash
python main.py
```

- **Where data is saved**: All records are stored in the `data/` folder:
  - `data/menu.json` stores the restaurant menu and `next_item_id` (seeded with 13 starter dishes on first run).
  - `data/orders.json` stores all customer orders and `next_order_id`.
  - If a JSON file becomes unreadable or corrupted, `JsonStorage` renames it to `<filename>.bak` before starting fresh.

---

## Main Menu Guide

1. **Manage Menu**: View the full menu or only available dishes, add a new dish, update a dish's price, or toggle whether a dish is available.
2. **Manage Orders**: Create a walk-in order (with a table number) or takeaway order (with a packaging fee), add or remove items on pending orders, view a formatted bill, list orders by status, complete an order, or cancel an order.
3. **Reports (Daily Sales & Popular Meals)**: View the daily sales summary for today or any `YYYY-MM-DD` date, and view the top 5 popular meals overall or for a specific date.
0. **Exit**: Quit the application cleanly.

---

## Project Structure

```text
.
├── main.py                  # Entry point that loads storage, seeds starter dishes, and starts the CLI
├── README.md                # Project documentation, class diagram, design notes, and sample output
├── data/
│   ├── menu.json            # Saved menu items and next item ID
│   └── orders.json          # Saved customer orders and next order ID
├── models/
│   ├── __init__.py          # Exports MenuItem, OrderItem, Order, WalkInOrder, and TakeawayOrder
│   ├── menu_item.py         # MenuItem class with price, name, category, and availability validation
│   ├── order_item.py        # OrderItem class that snapshots unit price and computes line totals
│   └── order.py             # Order base class plus WalkInOrder and TakeawayOrder subclasses
├── services/
│   ├── __init__.py          # Exports Menu, OrderManager, and SalesReport
│   ├── menu.py              # Menu class for adding, looking up, updating, and seeding dishes
│   ├── order_manager.py     # OrderManager class for creating, updating, completing, and saving orders
│   └── sales_report.py      # SalesReport class for daily sales summaries and popular meal rankings
├── storage/
│   ├── __init__.py          # Exports JsonStorage
│   └── json_storage.py      # JsonStorage class for JSON read/write, object reconstruction, and .bak backups
├── ui/
│   ├── __init__.py          # Exports run_cli
│   └── cli.py               # Terminal menus, input validation loops, Naira formatting, and receipts
└── tests/
    ├── __init__.py          # Marks tests as a Python test package
    ├── test_models.py       # Unit tests for models, validation, price snapshots, and legacy loading
    ├── test_services.py     # Unit tests for ordering rules, ID persistence, and sales/popularity reports
    ├── test_storage.py      # Unit tests for JSON round-trips, missing files, null entries, and backups
    └── test_cli.py          # Unit tests for CLI early ID checks, pending-order filtering, and NaN/Inf rejection
```

---

## Class Diagram

```mermaid
classDiagram
    class MenuItem {
        -int _item_id
        -str _name
        -str _category
        -float _price
        -bool _available
        +to_dict() dict
        +from_dict(data) MenuItem
    }

    class OrderItem {
        -int _item_id
        -str _item_name
        -float _unit_price
        -int _quantity
        +calculate_line_total() float
        +to_dict() dict
        +from_dict(data) OrderItem
    }

    class Order {
        <<abstract>>
        +str STATUS_PENDING
        +str STATUS_COMPLETED
        +str STATUS_CANCELLED
        +tuple VALID_STATUSES
        -int _order_id
        -str _customer_name
        -list _items
        -str _status
        -datetime _created_at
        -datetime _completed_at
        +order_type* str
        +type_label* str
        +packaging_fee float
        +add_item(order_item) None
        +remove_item(item_id) bool
        +calculate_subtotal() float
        +calculate_total()* float
        +mark_completed() None
        +mark_cancelled() None
        +to_dict() dict
        +from_dict(data) Order
    }

    class WalkInOrder {
        -int _table_number
        +order_type str
        +type_label str
        +calculate_total() float
        +to_dict() dict
        +from_dict(data) WalkInOrder
    }

    class TakeawayOrder {
        +float PACKAGING_FEE
        -float _packaging_fee
        +packaging_fee float
        +order_type str
        +type_label str
        +calculate_total() float
        +to_dict() dict
        +from_dict(data) TakeawayOrder
    }

    class Menu {
        -dict _items
        -int _next_item_id
        -JsonStorage _storage
        +attach_storage(storage) None
        +save() None
        +add_item(name, category, price, available) MenuItem
        +get_item(item_id) MenuItem
        +list_all_items() list
        +list_available_items() list
        +update_price(item_id, new_price) MenuItem
        +set_availability(item_id, available) MenuItem
        +seed_defaults(starter_items) None
        +to_dict() dict
        +from_dict(data, storage) Menu
    }

    class OrderManager {
        -Menu _menu
        -JsonStorage _storage
        -dict _orders
        -int _next_order_id
        +next_order_id int
        +takeaway_packaging_fee float
        +from_storage(menu, storage) OrderManager
        +save() None
        +create_walk_in_order(customer_name, table_number) WalkInOrder
        +create_takeaway_order(customer_name) TakeawayOrder
        +get_order(order_id) Order
        +list_orders(status) list
        +add_item_to_order(order_id, item_id, quantity) OrderItem
        +remove_item_from_order(order_id, item_id) None
        +complete_order(order_id) Order
        +cancel_order(order_id) Order
    }

    class SalesReport {
        -OrderManager _order_manager
        +get_completed_orders(target_date) list
        +daily_sales_summary(target_date) dict
        +popular_meals(target_date, top_n) list
    }

    class JsonStorage {
        -Path _data_dir
        -Path _menu_file
        -Path _orders_file
        +load_menu() Menu
        +save_menu(menu) None
        +load_orders_state() tuple
        +save_orders_state(orders, next_order_id) None
    }

    Order <|-- WalkInOrder
    Order <|-- TakeawayOrder
    Order *-- OrderItem
    Menu o-- MenuItem
    Menu --> JsonStorage
    OrderManager o-- Order
    OrderManager --> Menu
    OrderManager --> JsonStorage
    SalesReport --> OrderManager
```

---

## OOP Concepts

- **Encapsulation**: Attributes are stored as private fields (such as `_price`, `_quantity`, `_customer_name`, `_status`, `_items`, and `_table_number`) with `@property` getters and validating setters in `MenuItem` (`models/menu_item.py`), `OrderItem` (`models/order_item.py`), `Order`, `WalkInOrder`, and `TakeawayOrder` (`models/order.py`). For example, `Order.items` returns a copy of `_items` so external code cannot mutate the list directly, and setters reject empty names, `price <= 0`, `quantity < 1`, `NaN`, and `Infinity`.
- **Inheritance**: `WalkInOrder` and `TakeawayOrder` both inherit shared fields and methods (`order_id`, `customer_name`, `items`, `status`, `created_at`, `completed_at`, `add_item`, `calculate_subtotal`, `mark_completed`, `mark_cancelled`) from the abstract base class `Order` in `models/order.py`.
- **Polymorphism**: `Order` defines abstract `calculate_total()`, abstract `type_label`, and default `packaging_fee` (`0.0`). `WalkInOrder` and `TakeawayOrder` (`models/order.py`) provide their own implementations (`TakeawayOrder` overrides `packaging_fee` to `200.0` and `calculate_total()` to add it). Because of this, `SalesReport` (`services/sales_report.py`) and `display_order_receipt` (`ui/cli.py`) work on any `Order` without `isinstance` checks.
- **Abstraction**: All terminal I/O stays in `ui/cli.py`, which talks only to `Menu`, `OrderManager`, and `SalesReport` (`services/`). The UI never reads or writes JSON files directly and does not import `JsonStorage` (`storage/json_storage.py`), `WalkInOrder`, or `TakeawayOrder`.

---

## Design Decisions

- **Money stored as `float`**: Prices are stored as `float` because all dish prices and packaging fees in this app are whole Naira amounts (`₦2,500.00`, `₦200.00`), and `float` maps directly to JSON numbers without extra conversion code. If I needed to support kobo (like `₦125.50`) or percentage discounts without rounding errors, I would switch to `decimal.Decimal` (serialized as strings in JSON) or store prices as integer kobo (e.g., `250000` for `₦2,500.00`).
- **Daily sales use the completion date (`completed_at`)**: An order counts toward daily sales on the date it was actually completed (`completed_at`), not when it was opened (`created_at`). That way, an order started late at night and paid for the next morning appears in the next day's sales. For old saved orders created before `completed_at` existed, `from_dict()` sets `completed_at` to `None` and `SalesReport` falls back to `created_at`.
- **Removed or unavailable menu items never affect old orders**: When an item is added to an order, `OrderItem` copies the dish's `item_name` and `unit_price` at that moment. Even if a dish is later marked unavailable, repriced, or removed from `menu.json`, old orders still keep their original names, prices, and totals, and `orders.json` loads without checking `Menu`.
- **An order cannot be completed or cancelled twice**: Once an order leaves `pending`, `Order.mark_completed()` and `Order.mark_cancelled()` raise `ValueError` if called again (or if you try to cancel a completed order or complete a cancelled one). In addition, the CLI only lists pending orders and rejects non-pending order IDs right at the order selection prompt.

---

## How to Run the Tests

Run all unit tests from the project folder with:

```bash
python -m unittest discover -s tests -v
```

Real output:

```text
test_add_items_rejects_unknown_item_before_asking_quantity (test_cli.TestCLIValidation.test_add_items_rejects_unknown_item_before_asking_quantity) ... ok
test_non_pending_order_rejected_at_order_selection (test_cli.TestCLIValidation.test_non_pending_order_rejected_at_order_selection) ... ok
test_prompt_float_rejects_nan_and_inf (test_cli.TestCLIValidation.test_prompt_float_rejects_nan_and_inf) ... ok
test_update_price_rejects_unknown_item_before_asking_price (test_cli.TestCLIValidation.test_update_price_rejects_unknown_item_before_asking_price) ... ok
test_rejects_invalid_price_and_empty_name (test_models.TestMenuItem.test_rejects_invalid_price_and_empty_name) ... ok
test_valid_menu_item_and_round_trip (test_models.TestMenuItem.test_valid_menu_item_and_round_trip) ... ok
test_old_order_without_completed_at_loads_cleanly (test_models.TestOrderHierarchy.test_old_order_without_completed_at_loads_cleanly) ... ok
test_order_serialization_rebuilds_concrete_subclasses (test_models.TestOrderHierarchy.test_order_serialization_rebuilds_concrete_subclasses) ... ok
test_polymorphic_calculate_total (test_models.TestOrderHierarchy.test_polymorphic_calculate_total) ... ok
test_rejects_empty_customer_name_and_direct_order_instantiation (test_models.TestOrderHierarchy.test_rejects_empty_customer_name_and_direct_order_instantiation) ... ok
test_rejects_non_finite_takeaway_fee (test_models.TestOrderHierarchy.test_rejects_non_finite_takeaway_fee) ... ok
test_price_snapshot_independent_of_menu_item_changes (test_models.TestOrderItem.test_price_snapshot_independent_of_menu_item_changes) ... ok
test_rejects_non_finite_unit_price (test_models.TestOrderItem.test_rejects_non_finite_unit_price) ... ok
test_rejects_quantity_less_than_one (test_models.TestOrderItem.test_rejects_quantity_less_than_one) ... ok
test_daily_sales_counts_order_on_completion_date_not_creation_date (test_services.TestServices.test_daily_sales_counts_order_on_completion_date_not_creation_date) ... ok
test_daily_sales_for_given_date_filters_other_dates (test_services.TestServices.test_daily_sales_for_given_date_filters_other_dates) ... ok
test_order_id_persists_across_restarts (test_services.TestServices.test_order_id_persists_across_restarts) ... ok
test_sales_and_popularity_count_completed_orders_only (test_services.TestServices.test_sales_and_popularity_count_completed_orders_only) ... ok
test_unavailable_item_blocked_and_price_snapshot_preserved (test_services.TestServices.test_unavailable_item_blocked_and_price_snapshot_preserved) ... ok
test_corrupt_json_files_do_not_crash (test_storage.TestJsonStorage.test_corrupt_json_files_do_not_crash) ... ok
test_corrupt_menu_is_backed_up_before_seed_defaults_overwrites (test_storage.TestJsonStorage.test_corrupt_menu_is_backed_up_before_seed_defaults_overwrites) ... ok
test_missing_files_return_safe_defaults (test_storage.TestJsonStorage.test_missing_files_return_safe_defaults) ... ok
test_null_entry_in_json_list_does_not_crash_and_backs_up_file (test_storage.TestJsonStorage.test_null_entry_in_json_list_does_not_crash_and_backs_up_file) ... ok
test_save_and_reload_reconstructs_objects (test_storage.TestJsonStorage.test_save_and_reload_reconstructs_objects) ... ok

----------------------------------------------------------------------
Ran 24 tests in 0.187s

OK
```

---

## Sample Session (Real Output)

This output was recorded from running `python main.py`: creating a walk-in order (#1) and a takeaway order (#2), completing Order #1, cancelling Order #2, and viewing both reports.

```text
Welcome to Arewa Restaurant Order Management System

=== MAIN MENU ===
1. Manage Menu
2. Manage Orders
3. Reports (Daily Sales & Popular Meals)
0. Exit
Select an option: 
--- MANAGE ORDERS ---
1. Create New Order
2. Add Item to Pending Order
3. Remove Item from Pending Order
4. View Order & Bill
5. List Orders
6. Complete Order
7. Cancel Order
0. Back to Main Menu
Select an option: Customer name: Order type: 1. Walk-In   2. Takeaway (₦200.00 packaging fee)
Select order type (1 or 2): Table number: Created Order #1 for Amina Bello.
Add items to this order now? (y/n): 
--- AVAILABLE MENU ITEMS ---
ID   Dish                             Category               Price  Status
----------------------------------------------------------------------------
1    Tuwo Shinkafa with Miyan Kuka    Northern Dish      ₦2,500.00  Available
2    Tuwo Masara with Miyan Taushe    Northern Dish      ₦2,200.00  Available
3    Dambu Nama                       Northern Dish      ₦3,000.00  Available
4    Masa                             Northern Dish      ₦1,200.00  Available
5    Waina                            Northern Dish      ₦1,200.00  Available
6    Suya                             Grill              ₦2,000.00  Available
7    Kilishi                          Grill              ₦3,500.00  Available
8    Fura da Nono                     Drink              ₦1,500.00  Available
9    Kunun Zaki                       Drink                ₦800.00  Available
10   Zobo                             Drink                ₦700.00  Available
11   Jollof Rice                      Rice               ₦2,500.00  Available
12   Fried Rice                       Rice               ₦2,800.00  Available
13   Pounded Yam with Egusi           Swallow            ₦3,500.00  Available
Enter Menu Item ID (or 0 when done): Quantity: Added 2 x Tuwo Shinkafa with Miyan Kuka @ ₦2,500.00.

--- AVAILABLE MENU ITEMS ---
ID   Dish                             Category               Price  Status
----------------------------------------------------------------------------
1    Tuwo Shinkafa with Miyan Kuka    Northern Dish      ₦2,500.00  Available
2    Tuwo Masara with Miyan Taushe    Northern Dish      ₦2,200.00  Available
3    Dambu Nama                       Northern Dish      ₦3,000.00  Available
4    Masa                             Northern Dish      ₦1,200.00  Available
5    Waina                            Northern Dish      ₦1,200.00  Available
6    Suya                             Grill              ₦2,000.00  Available
7    Kilishi                          Grill              ₦3,500.00  Available
8    Fura da Nono                     Drink              ₦1,500.00  Available
9    Kunun Zaki                       Drink                ₦800.00  Available
10   Zobo                             Drink                ₦700.00  Available
11   Jollof Rice                      Rice               ₦2,500.00  Available
12   Fried Rice                       Rice               ₦2,800.00  Available
13   Pounded Yam with Egusi           Swallow            ₦3,500.00  Available
Enter Menu Item ID (or 0 when done): Quantity: Added 1 x Fura da Nono @ ₦1,500.00.

--- AVAILABLE MENU ITEMS ---
ID   Dish                             Category               Price  Status
----------------------------------------------------------------------------
1    Tuwo Shinkafa with Miyan Kuka    Northern Dish      ₦2,500.00  Available
2    Tuwo Masara with Miyan Taushe    Northern Dish      ₦2,200.00  Available
3    Dambu Nama                       Northern Dish      ₦3,000.00  Available
4    Masa                             Northern Dish      ₦1,200.00  Available
5    Waina                            Northern Dish      ₦1,200.00  Available
6    Suya                             Grill              ₦2,000.00  Available
7    Kilishi                          Grill              ₦3,500.00  Available
8    Fura da Nono                     Drink              ₦1,500.00  Available
9    Kunun Zaki                       Drink                ₦800.00  Available
10   Zobo                             Drink                ₦700.00  Available
11   Jollof Rice                      Rice               ₦2,500.00  Available
12   Fried Rice                       Rice               ₦2,800.00  Available
13   Pounded Yam with Egusi           Swallow            ₦3,500.00  Available
Enter Menu Item ID (or 0 when done): 
=== ORDER #1 (PENDING) ===
Customer : Amina Bello
Created  : 2026-12-16 13:56:06
Type     : Walk-In (Table 4)

Items:
  - [1] Tuwo Shinkafa with Miyan Kuka x2 @ ₦2,500.00 = ₦5,000.00
  - [8] Fura da Nono x1 @ ₦1,500.00 = ₦1,500.00

Subtotal : ₦6,500.00
TOTAL    : ₦6,500.00

--- MANAGE ORDERS ---
1. Create New Order
2. Add Item to Pending Order
3. Remove Item from Pending Order
4. View Order & Bill
5. List Orders
6. Complete Order
7. Cancel Order
0. Back to Main Menu
Select an option: Customer name: Order type: 1. Walk-In   2. Takeaway (₦200.00 packaging fee)
Select order type (1 or 2): Created Order #2 for Sadiq Musa.
Add items to this order now? (y/n): 
--- AVAILABLE MENU ITEMS ---
ID   Dish                             Category               Price  Status
----------------------------------------------------------------------------
1    Tuwo Shinkafa with Miyan Kuka    Northern Dish      ₦2,500.00  Available
2    Tuwo Masara with Miyan Taushe    Northern Dish      ₦2,200.00  Available
3    Dambu Nama                       Northern Dish      ₦3,000.00  Available
4    Masa                             Northern Dish      ₦1,200.00  Available
5    Waina                            Northern Dish      ₦1,200.00  Available
6    Suya                             Grill              ₦2,000.00  Available
7    Kilishi                          Grill              ₦3,500.00  Available
8    Fura da Nono                     Drink              ₦1,500.00  Available
9    Kunun Zaki                       Drink                ₦800.00  Available
10   Zobo                             Drink                ₦700.00  Available
11   Jollof Rice                      Rice               ₦2,500.00  Available
12   Fried Rice                       Rice               ₦2,800.00  Available
13   Pounded Yam with Egusi           Swallow            ₦3,500.00  Available
Enter Menu Item ID (or 0 when done): Quantity: Added 1 x Kilishi @ ₦3,500.00.

--- AVAILABLE MENU ITEMS ---
ID   Dish                             Category               Price  Status
----------------------------------------------------------------------------
1    Tuwo Shinkafa with Miyan Kuka    Northern Dish      ₦2,500.00  Available
2    Tuwo Masara with Miyan Taushe    Northern Dish      ₦2,200.00  Available
3    Dambu Nama                       Northern Dish      ₦3,000.00  Available
4    Masa                             Northern Dish      ₦1,200.00  Available
5    Waina                            Northern Dish      ₦1,200.00  Available
6    Suya                             Grill              ₦2,000.00  Available
7    Kilishi                          Grill              ₦3,500.00  Available
8    Fura da Nono                     Drink              ₦1,500.00  Available
9    Kunun Zaki                       Drink                ₦800.00  Available
10   Zobo                             Drink                ₦700.00  Available
11   Jollof Rice                      Rice               ₦2,500.00  Available
12   Fried Rice                       Rice               ₦2,800.00  Available
13   Pounded Yam with Egusi           Swallow            ₦3,500.00  Available
Enter Menu Item ID (or 0 when done): 
=== ORDER #2 (PENDING) ===
Customer : Sadiq Musa
Created  : 2026-12-16 13:56:06
Type     : Takeaway

Items:
  - [7] Kilishi x1 @ ₦3,500.00 = ₦3,500.00

Subtotal : ₦3,500.00
Packaging: ₦200.00
TOTAL    : ₦3,700.00

--- MANAGE ORDERS ---
1. Create New Order
2. Add Item to Pending Order
3. Remove Item from Pending Order
4. View Order & Bill
5. List Orders
6. Complete Order
7. Cancel Order
0. Back to Main Menu
Select an option: 
--- PENDING ORDERS ---
ID    Type       Customer             Status             Total
--------------------------------------------------------------
1     walk_in    Amina Bello          pending        ₦6,500.00
2     takeaway   Sadiq Musa           pending        ₦3,700.00
Enter Order ID (or 0 to cancel): Order #1 completed.

=== ORDER #1 (COMPLETED) ===
Customer : Amina Bello
Created  : 2026-12-16 13:56:06
Type     : Walk-In (Table 4)

Items:
  - [1] Tuwo Shinkafa with Miyan Kuka x2 @ ₦2,500.00 = ₦5,000.00
  - [8] Fura da Nono x1 @ ₦1,500.00 = ₦1,500.00

Subtotal : ₦6,500.00
TOTAL    : ₦6,500.00

--- MANAGE ORDERS ---
1. Create New Order
2. Add Item to Pending Order
3. Remove Item from Pending Order
4. View Order & Bill
5. List Orders
6. Complete Order
7. Cancel Order
0. Back to Main Menu
Select an option: 
--- PENDING ORDERS ---
ID    Type       Customer             Status             Total
--------------------------------------------------------------
2     takeaway   Sadiq Musa           pending        ₦3,700.00
Enter Order ID (or 0 to cancel): Order #2 has been cancelled.

--- MANAGE ORDERS ---
1. Create New Order
2. Add Item to Pending Order
3. Remove Item from Pending Order
4. View Order & Bill
5. List Orders
6. Complete Order
7. Cancel Order
0. Back to Main Menu
Select an option: 
=== MAIN MENU ===
1. Manage Menu
2. Manage Orders
3. Reports (Daily Sales & Popular Meals)
0. Exit
Select an option: 
--- SALES & POPULARITY REPORTS ---
1. Daily Sales Report
2. Popular Meals Report
0. Back to Main Menu
Select an option: Enter date YYYY-MM-DD (leave blank for today): 
--- DAILY SALES REPORT (2026-12-16) ---
Completed Orders : 1
  Walk-In Orders : 1
  Takeaway Orders: 0
Packaging Fees   : ₦0.00
Total Revenue    : ₦6,500.00

--- SALES & POPULARITY REPORTS ---
1. Daily Sales Report
2. Popular Meals Report
0. Back to Main Menu
Select an option: Filter by date YYYY-MM-DD (leave blank for all completed orders): 
--- POPULAR MEALS (All-Time) ---
Rank  Dish                             Qty Sold        Revenue
---------------------------------------------------------------
1     Tuwo Shinkafa with Miyan Kuka           2      ₦5,000.00
2     Fura da Nono                            1      ₦1,500.00

--- SALES & POPULARITY REPORTS ---
1. Daily Sales Report
2. Popular Meals Report
0. Back to Main Menu
Select an option: 
=== MAIN MENU ===
1. Manage Menu
2. Manage Orders
3. Reports (Daily Sales & Popular Meals)
0. Exit
Select an option: Goodbye!
```
