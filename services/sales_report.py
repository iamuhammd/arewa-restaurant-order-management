"""SalesReport service generating daily sales and popular meal analytics."""

from datetime import date
from typing import Any

from models.order import Order
from services.order_manager import OrderManager


class SalesReport:
    """Computes sales and popularity reports strictly from completed orders."""

    def __init__(self, order_manager: OrderManager) -> None:
        """Initialize SalesReport with an OrderManager."""
        self._order_manager = order_manager

    def get_completed_orders(self, target_date: date | None = None) -> list[Order]:
        """Return completed orders, optionally filtered by completion date."""
        completed = self._order_manager.list_orders(status=Order.STATUS_COMPLETED)
        if target_date is None:
            return completed
        return [
            order
            for order in completed
            if (order.completed_at or order.created_at).date() == target_date
        ]

    def daily_sales_summary(self, target_date: date | None = None) -> dict[str, Any]:
        """Summarize completed order counts, fees, and revenue for a date."""
        report_date = target_date or date.today()
        completed = self.get_completed_orders(report_date)

        walk_in_count = 0
        takeaway_count = 0
        packaging_fees = 0.0
        total_revenue = 0.0

        for order in completed:
            total_revenue += order.calculate_total()
            packaging_fees += order.packaging_fee
            if order.order_type == "takeaway":
                takeaway_count += 1
            else:
                walk_in_count += 1

        return {
            "date": report_date.isoformat(),
            "total_orders": len(completed),
            "walk_in_orders": walk_in_count,
            "takeaway_orders": takeaway_count,
            "packaging_fees": packaging_fees,
            "total_revenue": total_revenue,
        }

    def popular_meals(
        self,
        target_date: date | None = None,
        top_n: int = 5,
    ) -> list[dict[str, Any]]:
        """Rank meals by quantity sold across completed orders."""
        if isinstance(top_n, bool) or not isinstance(top_n, int) or top_n < 1:
            raise ValueError("top_n must be a positive integer.")

        completed = self.get_completed_orders(target_date)
        totals_by_item: dict[int, dict[str, Any]] = {}

        for order in completed:
            for item in order.items:
                if item.item_id not in totals_by_item:
                    totals_by_item[item.item_id] = {
                        "item_id": item.item_id,
                        "item_name": item.item_name,
                        "quantity_sold": 0,
                        "revenue": 0.0,
                    }
                entry = totals_by_item[item.item_id]
                entry["quantity_sold"] += item.quantity
                entry["revenue"] += item.calculate_line_total()

        ranked = sorted(
            totals_by_item.values(),
            key=lambda row: (-row["quantity_sold"], -row["revenue"], row["item_name"]),
        )
        return ranked[:top_n]
