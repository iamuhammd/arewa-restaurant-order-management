# Arewa Restaurant Order Management App: Project Rules

## Context
Class project (Python, OOP) for a Nigerian restaurant serving Northern Nigerian meals plus popular dishes. Customers are walk-in and takeaway. Problems to solve: tracking available menu items, bill errors, handling multiple orders, spotting popular meals, monitoring daily sales.

## Hard constraints
- Python 3.10+, standard library only. No pip installs.
- Terminal (CLI) app. No GUI, no web.
- OOP is the main grading point. Every concept lives in a class.
- Persist data as JSON files in a data/ folder.
- Currency is Naira, formatted like ₦2,500.00.

## Architecture
- Layout: models/, services/, storage/, ui/, tests/, main.py
- Classes: MenuItem, Menu, OrderItem, Order (base), WalkInOrder, TakeawayOrder, OrderManager, SalesReport, and a storage class.
- Show encapsulation (private attributes with validated properties), inheritance, polymorphism (calculate_total), and abstraction (UI only talks to managers).
- Business logic never calls input() or print(). Only ui/ does I/O.

## Business rules
- Only available items can be ordered.
- OrderItem snapshots the unit price at order time.
- Order IDs auto-increment and survive app restarts.
- TakeawayOrder adds a packaging fee (constant, default ₦200).
- Only completed orders count in sales and popularity reports.
- Every order stores a datetime timestamp.
- Reject: price <= 0, quantity < 1, empty customer name, unknown item ID. Never crash on bad input, re-prompt instead.

## Style
- Type hints, docstrings on every class and public method, PEP 8, small functions.
- Plain code a student can explain line by line. No clever tricks.
- Comments explain why, not what.
