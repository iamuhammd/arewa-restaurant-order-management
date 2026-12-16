---
name: oop-audit
description: Audits the Arewa Restaurant Python project against the class brief and OOP concepts. Use when the user asks to review, audit, check, grade, or prepare the project for submission. Not for writing new features.
---

# OOP Audit

## Goal
Give an honest PASS / PARTIAL / FAIL audit of the project.

## Instructions
1. Read every file in models/, services/, storage/, ui/ and main.py.
2. Score each checklist item with the file and line that proves it.
3. Run the tests and a full app run. Report real output, not assumptions.
4. End with the top 5 fixes ranked by impact.

## Checklist
Brief coverage: menu with availability, automatic bills, multiple orders, popular meals report, daily sales report.
OOP: encapsulation (private attrs, validated properties), inheritance (WalkInOrder and TakeawayOrder extend Order), polymorphism (calculate_total overridden), abstraction (UI uses OrderManager only).
Robustness: bad input handled, unavailable items blocked, cancelled orders excluded from reports, price snapshot works, order ID persists, missing or corrupt JSON file handled.
Quality: type hints, docstrings, no business logic in ui/, no duplicated code.

## Constraints
- Report only. Do not change code during the audit, wait for approval.
- No praise padding. Be specific about weaknesses.
