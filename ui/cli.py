"""Terminal CLI presentation layer. All input() and print() calls live here."""

from datetime import date, datetime
import math

from models.order import Order
from services.menu import Menu
from services.order_manager import OrderManager
from services.sales_report import SalesReport


def format_naira(amount: float) -> str:
    """Format a numeric amount as Nigerian Naira (e.g., ₦2,500.00)."""
    return f"₦{amount:,.2f}"


def prompt_non_empty(prompt_text: str) -> str:
    """Prompt until the user enters a non-empty string."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def prompt_int(prompt_text: str, min_value: int | None = None) -> int:
    """Prompt until the user enters a valid integer meeting min_value."""
    while True:
        raw = input(prompt_text).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a valid whole number.")
            continue

        if min_value is not None and value < min_value:
            print(f"Value must be at least {min_value}. Please try again.")
            continue
        return value


def prompt_float(prompt_text: str, greater_than_zero: bool = False) -> float:
    """Prompt until the user enters a valid number."""
    while True:
        raw = input(prompt_text).strip()
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if not math.isfinite(value):
            print("Please enter a valid finite number.")
            continue
        if greater_than_zero and value <= 0:
            print("Amount must be greater than zero. Please try again.")
            continue
        return value


def prompt_bool(prompt_text: str) -> bool:
    """Prompt for a yes/no response and return True or False."""
    while True:
        raw = input(prompt_text).strip().lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("Please enter 'y' for yes or 'n' for no.")


def prompt_optional_date(prompt_text: str) -> date | None:
    """Prompt for a YYYY-MM-DD date, returning None if left blank."""
    while True:
        raw = input(prompt_text).strip()
        if not raw:
            return None
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2026-12-16).")


def display_menu_items(menu: Menu, only_available: bool = False) -> None:
    """Print menu items in a readable table."""
    items = menu.list_available_items() if only_available else menu.list_all_items()
    if not items:
        print("\nNo menu items found.")
        return

    title = "AVAILABLE MENU ITEMS" if only_available else "FULL RESTAURANT MENU"
    print(f"\n--- {title} ---")
    print(f"{'ID':<4} {'Dish':<32} {'Category':<15} {'Price':>12}  {'Status'}")
    print("-" * 76)
    for item in items:
        status = "Available" if item.available else "Unavailable"
        print(
            f"{item.item_id:<4} {item.name:<32} {item.category:<15} "
            f"{format_naira(item.price):>12}  {status}"
        )


def display_order_receipt(order: Order) -> None:
    """Print detailed line items, fees, and total for a single order."""
    print(f"\n=== ORDER #{order.order_id} ({order.status.upper()}) ===")
    print(f"Customer : {order.customer_name}")
    print(f"Created  : {order.created_at.strftime('%Y-%m-%d %H:%M:%S')}")

    print(f"Type     : {order.type_label}")

    if not order.items:
        print("Items    : (none added yet)")
    else:
        print("\nItems:")
        for item in order.items:
            line_total = item.calculate_line_total()
            print(
                f"  - [{item.item_id}] {item.item_name} x{item.quantity} "
                f"@ {format_naira(item.unit_price)} = {format_naira(line_total)}"
            )

    print(f"\nSubtotal : {format_naira(order.calculate_subtotal())}")
    if order.packaging_fee > 0:
        print(f"Packaging: {format_naira(order.packaging_fee)}")
    print(f"TOTAL    : {format_naira(order.calculate_total())}")


def _handle_manage_menu(menu: Menu) -> None:
    """Run the menu management submenu."""
    while True:
        print("\n--- MANAGE MENU ---")
        print("1. View All Menu Items")
        print("2. View Available Menu Items")
        print("3. Add New Menu Item")
        print("4. Update Item Price")
        print("5. Toggle Item Availability")
        print("0. Back to Main Menu")

        choice = input("Select an option: ").strip()
        if choice == "0":
            return
        if choice == "1":
            display_menu_items(menu, only_available=False)
        elif choice == "2":
            display_menu_items(menu, only_available=True)
        elif choice == "3":
            _add_menu_item_flow(menu)
        elif choice == "4":
            _update_price_flow(menu)
        elif choice == "5":
            _toggle_availability_flow(menu)
        else:
            print("Invalid option. Please choose between 0 and 5.")


def _add_menu_item_flow(menu: Menu) -> None:
    """Prompt for details and add a new item to the menu."""
    name = prompt_non_empty("Dish name: ")
    category = prompt_non_empty("Category (e.g. Northern Dish, Grill, Drink): ")
    price = prompt_float("Price in Naira: ", greater_than_zero=True)
    available = prompt_bool("Is it available right now? (y/n): ")
    try:
        item = menu.add_item(name=name, category=category, price=price, available=available)
        print(f"Added #{item.item_id} '{item.name}' at {format_naira(item.price)}.")
    except ValueError as err:
        print(f"Could not add item: {err}")


def _update_price_flow(menu: Menu) -> None:
    """Prompt for item ID and new price, re-prompting on invalid ID or price."""
    display_menu_items(menu, only_available=False)
    if not menu.list_all_items():
        return

    while True:
        item_id = prompt_int("Enter Menu Item ID (or 0 to cancel): ", min_value=0)
        if item_id == 0:
            return
        try:
            menu.get_item(item_id)
        except ValueError as err:
            print(f"Error: {err} Please try again.")
            continue

        new_price = prompt_float("Enter new price in Naira: ", greater_than_zero=True)
        item = menu.update_price(item_id, new_price)
        print(f"Updated '{item.name}' price to {format_naira(item.price)}.")
        return


def _toggle_availability_flow(menu: Menu) -> None:
    """Prompt for item ID and set availability."""
    display_menu_items(menu, only_available=False)
    if not menu.list_all_items():
        return

    while True:
        item_id = prompt_int("Enter Menu Item ID (or 0 to cancel): ", min_value=0)
        if item_id == 0:
            return
        try:
            item = menu.get_item(item_id)
        except ValueError as err:
            print(f"Error: {err} Please try again.")
            continue

        new_status = not item.available
        updated = menu.set_availability(item_id, new_status)
        label = "Available" if updated.available else "Unavailable"
        print(f"'{updated.name}' is now marked {label}.")
        return


def _handle_manage_orders(menu: Menu, order_manager: OrderManager) -> None:
    """Run the order management submenu."""
    while True:
        print("\n--- MANAGE ORDERS ---")
        print("1. Create New Order")
        print("2. Add Item to Pending Order")
        print("3. Remove Item from Pending Order")
        print("4. View Order & Bill")
        print("5. List Orders")
        print("6. Complete Order")
        print("7. Cancel Order")
        print("0. Back to Main Menu")

        choice = input("Select an option: ").strip()
        if choice == "0":
            return
        if choice == "1":
            _create_order_flow(menu, order_manager)
        elif choice == "2":
            _add_item_to_order_flow(menu, order_manager)
        elif choice == "3":
            _remove_item_from_order_flow(order_manager)
        elif choice == "4":
            _view_order_flow(order_manager)
        elif choice == "5":
            _list_orders_flow(order_manager)
        elif choice == "6":
            _complete_order_flow(order_manager)
        elif choice == "7":
            _cancel_order_flow(order_manager)
        else:
            print("Invalid option. Please choose between 0 and 7.")


def _create_order_flow(menu: Menu, order_manager: OrderManager) -> None:
    """Create a WalkInOrder or TakeawayOrder and optionally add initial items."""
    customer_name = prompt_non_empty("Customer name: ")
    fee_text = format_naira(order_manager.takeaway_packaging_fee)
    while True:
        print(f"Order type: 1. Walk-In   2. Takeaway ({fee_text} packaging fee)")
        order_type = input("Select order type (1 or 2): ").strip()
        if order_type == "1":
            table_number = prompt_int("Table number: ", min_value=1)
            order = order_manager.create_walk_in_order(customer_name, table_number)
            break
        if order_type == "2":
            order = order_manager.create_takeaway_order(customer_name)
            break
        print("Please enter 1 for Walk-In or 2 for Takeaway.")

    print(f"Created Order #{order.order_id} for {order.customer_name}.")
    if prompt_bool("Add items to this order now? (y/n): "):
        _add_items_loop(menu, order_manager, order.order_id)
        display_order_receipt(order_manager.get_order(order.order_id))


def _add_items_loop(menu: Menu, order_manager: OrderManager, order_id: int) -> None:
    """Repeatedly add available items to a pending order."""
    while True:
        display_menu_items(menu, only_available=True)
        if not menu.list_available_items():
            return

        item_id = prompt_int("Enter Menu Item ID (or 0 when done): ", min_value=0)
        if item_id == 0:
            return

        try:
            menu_item = menu.get_item(item_id)
        except ValueError as err:
            print(f"Could not add item: {err}")
            continue
        if not menu_item.available:
            print(
                f"Could not add item: '{menu_item.name}' is currently unavailable and cannot be ordered."
            )
            continue

        quantity = prompt_int("Quantity: ", min_value=1)
        try:
            added = order_manager.add_item_to_order(order_id, item_id, quantity)
            print(
                f"Added {added.quantity} x {added.item_name} "
                f"@ {format_naira(added.unit_price)}."
            )
        except ValueError as err:
            print(f"Could not add item: {err}")


def _prompt_existing_order_id(
    order_manager: OrderManager,
    only_pending: bool = False,
) -> int | None:
    """Prompt for a valid order ID (optionally pending only) or 0 to cancel."""
    while True:
        order_id = prompt_int("Enter Order ID (or 0 to cancel): ", min_value=0)
        if order_id == 0:
            return None
        try:
            order = order_manager.get_order(order_id)
        except ValueError as err:
            print(f"Error: {err} Please try again.")
            continue

        if only_pending and order.status != Order.STATUS_PENDING:
            print(
                f"Order #{order_id} is {order.status} and cannot be modified. "
                "Please choose a pending order."
            )
            continue
        return order_id


def _add_item_to_order_flow(menu: Menu, order_manager: OrderManager) -> None:
    """Select a pending order and add items to it."""
    _print_orders_summary(order_manager.list_orders(status=Order.STATUS_PENDING), "PENDING ORDERS")
    order_id = _prompt_existing_order_id(order_manager, only_pending=True)
    if order_id is None:
        return
    _add_items_loop(menu, order_manager, order_id)


def _remove_item_from_order_flow(order_manager: OrderManager) -> None:
    """Select a pending order and remove a line item."""
    _print_orders_summary(order_manager.list_orders(status=Order.STATUS_PENDING), "PENDING ORDERS")
    order_id = _prompt_existing_order_id(order_manager, only_pending=True)
    if order_id is None:
        return

    order = order_manager.get_order(order_id)
    display_order_receipt(order)
    if not order.items:
        return

    item_id = prompt_int("Enter Menu Item ID to remove: ", min_value=1)
    try:
        order_manager.remove_item_from_order(order_id, item_id)
        print(f"Removed item #{item_id} from Order #{order_id}.")
    except ValueError as err:
        print(f"Error: {err}")


def _view_order_flow(order_manager: OrderManager) -> None:
    """Display the detailed bill for a selected order."""
    order_id = _prompt_existing_order_id(order_manager)
    if order_id is None:
        return
    display_order_receipt(order_manager.get_order(order_id))


def _print_orders_summary(orders: list[Order], heading: str) -> None:
    """Print a summary table of orders."""
    print(f"\n--- {heading} ---")
    if not orders:
        print("No orders found.")
        return

    print(f"{'ID':<5} {'Type':<10} {'Customer':<20} {'Status':<11} {'Total':>12}")
    print("-" * 62)
    for order in orders:
        print(
            f"{order.order_id:<5} {order.order_type:<10} "
            f"{order.customer_name:<20} {order.status:<11} "
            f"{format_naira(order.calculate_total()):>12}"
        )


def _list_orders_flow(order_manager: OrderManager) -> None:
    """Filter and display orders by status."""
    print("Filter: 1. All  2. Pending  3. Completed  4. Cancelled")
    choice = input("Choose filter (default 1): ").strip() or "1"
    status_map = {
        "1": (None, "ALL ORDERS"),
        "2": (Order.STATUS_PENDING, "PENDING ORDERS"),
        "3": (Order.STATUS_COMPLETED, "COMPLETED ORDERS"),
        "4": (Order.STATUS_CANCELLED, "CANCELLED ORDERS"),
    }
    if choice not in status_map:
        print("Invalid filter option.")
        return
    status, heading = status_map[choice]
    _print_orders_summary(order_manager.list_orders(status=status), heading)


def _complete_order_flow(order_manager: OrderManager) -> None:
    """Mark a pending order as completed and print its final bill."""
    _print_orders_summary(order_manager.list_orders(status=Order.STATUS_PENDING), "PENDING ORDERS")
    order_id = _prompt_existing_order_id(order_manager, only_pending=True)
    if order_id is None:
        return
    try:
        completed = order_manager.complete_order(order_id)
        print(f"Order #{completed.order_id} completed.")
        display_order_receipt(completed)
    except ValueError as err:
        print(f"Could not complete order: {err}")


def _cancel_order_flow(order_manager: OrderManager) -> None:
    """Mark a pending order as cancelled."""
    _print_orders_summary(order_manager.list_orders(status=Order.STATUS_PENDING), "PENDING ORDERS")
    order_id = _prompt_existing_order_id(order_manager, only_pending=True)
    if order_id is None:
        return
    try:
        cancelled = order_manager.cancel_order(order_id)
        print(f"Order #{cancelled.order_id} has been cancelled.")
    except ValueError as err:
        print(f"Could not cancel order: {err}")


def _handle_reports(sales_report: SalesReport) -> None:
    """Run the reports submenu for daily sales and popular meals."""
    while True:
        print("\n--- SALES & POPULARITY REPORTS ---")
        print("1. Daily Sales Report")
        print("2. Popular Meals Report")
        print("0. Back to Main Menu")

        choice = input("Select an option: ").strip()
        if choice == "0":
            return
        if choice == "1":
            target_date = prompt_optional_date(
                "Enter date YYYY-MM-DD (leave blank for today): "
            )
            summary = sales_report.daily_sales_summary(target_date)
            print(f"\n--- DAILY SALES REPORT ({summary['date']}) ---")
            print(f"Completed Orders : {summary['total_orders']}")
            print(f"  Walk-In Orders : {summary['walk_in_orders']}")
            print(f"  Takeaway Orders: {summary['takeaway_orders']}")
            print(f"Packaging Fees   : {format_naira(summary['packaging_fees'])}")
            print(f"Total Revenue    : {format_naira(summary['total_revenue'])}")
        elif choice == "2":
            target_date = prompt_optional_date(
                "Filter by date YYYY-MM-DD (leave blank for all completed orders): "
            )
            popular = sales_report.popular_meals(target_date=target_date, top_n=5)
            label = target_date.isoformat() if target_date else "All-Time"
            print(f"\n--- POPULAR MEALS ({label}) ---")
            if not popular:
                print("No completed order items found for this period.")
                continue
            print(f"{'Rank':<5} {'Dish':<32} {'Qty Sold':>8} {'Revenue':>14}")
            print("-" * 63)
            for idx, row in enumerate(popular, start=1):
                print(
                    f"{idx:<5} {row['item_name']:<32} "
                    f"{row['quantity_sold']:>8} {format_naira(row['revenue']):>14}"
                )
        else:
            print("Invalid option. Please choose 0, 1, or 2.")


def run_cli(
    menu: Menu,
    order_manager: OrderManager,
    sales_report: SalesReport,
) -> None:
    """Run the interactive Arewa Restaurant CLI main loop."""
    print("Welcome to Arewa Restaurant Order Management System")
    while True:
        print("\n=== MAIN MENU ===")
        print("1. Manage Menu")
        print("2. Manage Orders")
        print("3. Reports (Daily Sales & Popular Meals)")
        print("0. Exit")

        choice = input("Select an option: ").strip()
        if choice == "1":
            _handle_manage_menu(menu)
        elif choice == "2":
            _handle_manage_orders(menu, order_manager)
        elif choice == "3":
            _handle_reports(sales_report)
        elif choice == "0":
            print("Goodbye!")
            return
        else:
            print("Invalid choice. Please enter 0, 1, 2, or 3.")
