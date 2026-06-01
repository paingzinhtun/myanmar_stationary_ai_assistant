from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "retail.db"


def read_table(table_name: str) -> pd.DataFrame:
    if not DATABASE_PATH.exists():
        return pd.DataFrame()

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            return pd.read_sql_query(f"SELECT * FROM {table_name}", connection)
    except (sqlite3.Error, pd.errors.DatabaseError):
        return pd.DataFrame()


def format_mmk(value: float) -> str:
    return f"{value:,.0f} MMK"


def get_business_summary_context() -> str:
    summary = read_table("business_summary")
    if summary.empty:
        return "Business summary data is not available."

    row = summary.iloc[0]
    return "\n".join(
        [
            "Business summary:",
            f"- Total revenue: {format_mmk(row['total_revenue'])}",
            f"- Total gross profit: {format_mmk(row['total_gross_profit'])}",
            f"- Total expenses: {format_mmk(row['total_expenses'])}",
            f"- Estimated net profit: {format_mmk(row['estimated_net_profit'])}",
        ]
    )


def get_low_stock_context(limit: int = 10) -> str:
    inventory = read_table("inventory_summary")
    if inventory.empty:
        return "Low-stock inventory data is not available."

    low_stock = inventory[inventory["stock_status"].isin(["LOW_STOCK", "OUT_OF_STOCK"])].copy()
    if low_stock.empty:
        return "No low-stock or out-of-stock products are currently listed."

    low_stock["current_stock"] = pd.to_numeric(low_stock["current_stock"], errors="coerce").fillna(0)
    low_stock = low_stock.sort_values(["stock_status", "current_stock"]).head(limit)

    lines = ["Low-stock and out-of-stock products:"]
    for _, row in low_stock.iterrows():
        lines.append(
            f"- {row['product_name']} ({row['category']}): stock {row['current_stock']:.0f}, "
            f"reorder level {row['reorder_level']}, status {row['stock_status']}"
        )
    return "\n".join(lines)


def get_reorder_context(limit: int = 10) -> str:
    reorder = read_table("reorder_recommendations")
    if reorder.empty:
        return "Reorder recommendation data is not available."

    priority_order = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
    reorder = reorder.copy()
    reorder["priority_rank"] = reorder["priority"].map(priority_order).fillna(9)
    reorder["recommended_order_qty"] = pd.to_numeric(
        reorder["recommended_order_qty"], errors="coerce"
    ).fillna(0)
    reorder = reorder.sort_values(["priority_rank", "recommended_order_qty"], ascending=[True, False]).head(limit)

    lines = ["Reorder recommendations:"]
    for _, row in reorder.iterrows():
        lines.append(
            f"- {row['product_name']} ({row['category']}): priority {row['priority']}, "
            f"order {row['recommended_order_qty']:.0f} units. Reason: {row['reason']}"
        )
    return "\n".join(lines)


def get_profit_context(limit: int = 10) -> str:
    product_profit = read_table("product_profit_summary")
    category_profit = read_table("category_profit_summary")

    sections = []
    if not category_profit.empty:
        category_profit = category_profit.copy()
        category_profit["gross_profit"] = pd.to_numeric(category_profit["gross_profit"], errors="coerce").fillna(0)
        category_profit = category_profit.sort_values("gross_profit", ascending=False).head(limit)
        lines = ["Top category profit:"]
        for _, row in category_profit.iterrows():
            lines.append(
                f"- {row['category']}: revenue {format_mmk(row['total_revenue'])}, "
                f"gross profit {format_mmk(row['gross_profit'])}, margin {row['gross_margin_percent']}%"
            )
        sections.append("\n".join(lines))

    if not product_profit.empty:
        product_profit = product_profit.copy()
        product_profit["gross_profit"] = pd.to_numeric(product_profit["gross_profit"], errors="coerce").fillna(0)
        product_profit = product_profit.sort_values("gross_profit", ascending=False).head(limit)
        lines = ["Top product profit:"]
        for _, row in product_profit.iterrows():
            lines.append(
                f"- {row['product_name']} ({row['category']}): gross profit "
                f"{format_mmk(row['gross_profit'])}, margin {row['gross_margin_percent']}%"
            )
        sections.append("\n".join(lines))

    return "\n\n".join(sections) if sections else "Profit data is not available."


def get_slow_moving_context(limit: int = 10) -> str:
    inventory = read_table("inventory_summary")
    if inventory.empty:
        return "Slow-moving inventory data is not available."

    slow_moving_flag = inventory["slow_moving"].astype("string").str.lower().isin(["true", "1", "yes"])
    slow_moving = inventory[slow_moving_flag].copy()
    if slow_moving.empty:
        return "No slow-moving products are currently listed."

    slow_moving["avg_daily_sales_30d"] = pd.to_numeric(
        slow_moving["avg_daily_sales_30d"], errors="coerce"
    ).fillna(0)
    slow_moving["stock_value"] = pd.to_numeric(slow_moving["stock_value"], errors="coerce").fillna(0)
    slow_moving = slow_moving.sort_values(["stock_value", "current_stock"], ascending=False).head(limit)

    lines = ["Slow-moving products:"]
    for _, row in slow_moving.iterrows():
        lines.append(
            f"- {row['product_name']} ({row['category']}): current stock {row['current_stock']}, "
            f"avg daily sales {row['avg_daily_sales_30d']}, stock value {format_mmk(row['stock_value'])}"
        )
    return "\n".join(lines)


def build_full_business_context(question: str) -> str:
    question_lower = question.lower()
    sections = [get_business_summary_context()]

    if any(keyword in question_lower for keyword in ["reorder", "order", "supplier", "buy"]):
        sections.append(get_reorder_context())
        sections.append(get_low_stock_context())

    if any(keyword in question_lower for keyword in ["low stock", "stockout", "out of stock", "inventory"]):
        sections.append(get_low_stock_context())

    if any(keyword in question_lower for keyword in ["profit", "margin", "profitable", "net profit"]):
        sections.append(get_profit_context())

    if any(keyword in question_lower for keyword in ["slow moving", "slow-moving", "not selling"]):
        sections.append(get_slow_moving_context())

    if any(keyword in question_lower for keyword in ["category", "sales", "revenue"]):
        sections.append(get_profit_context(limit=5))

    deduped_sections = []
    seen = set()
    for section in sections:
        if section in seen:
            continue
        seen.add(section)
        deduped_sections.append(section)

    return "\n\n".join(deduped_sections)
