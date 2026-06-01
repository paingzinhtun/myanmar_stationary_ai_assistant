from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

from load import DATABASE_PATH, load_table


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
REORDER_OUTPUT_PATH = PROCESSED_DATA_DIR / "reorder_recommendations.csv"

DEFAULT_SAFETY_BUFFER_DAYS = 7


def calculate_reorder_recommendations(
    inventory_summary: pd.DataFrame,
    product_profit_summary: pd.DataFrame,
    products: pd.DataFrame,
    sales: pd.DataFrame,
    suppliers: pd.DataFrame | None = None,
    safety_buffer_days: int = DEFAULT_SAFETY_BUFFER_DAYS,
) -> pd.DataFrame:
    inventory = prepare_inventory(inventory_summary)
    profit = prepare_profit(product_profit_summary)
    product_lookup = prepare_product_lookup(products, suppliers)

    reorder = inventory.merge(profit, on="product_id", how="left")
    reorder = reorder.merge(product_lookup, on="product_id", how="left", suffixes=("", "_product"))
    reorder["gross_margin_percent"] = reorder["gross_margin_percent"].fillna(0)
    reorder["lead_time_days"] = reorder["lead_time_days"].fillna(0)

    close_to_stockout = reorder["days_of_stock_remaining"].notna() & (
        reorder["days_of_stock_remaining"] <= reorder["lead_time_days"] + safety_buffer_days
    )
    low_stock = reorder["current_stock"] <= reorder["reorder_level"]
    reorder_candidates = reorder[low_stock | close_to_stockout].copy()

    target_stock = pd.concat(
        [
            reorder_candidates["reorder_level"] * 2,
            reorder_candidates["avg_daily_sales_30d"] * 30,
        ],
        axis=1,
    ).max(axis=1)
    reorder_candidates["recommended_order_qty"] = (
        target_stock - reorder_candidates["current_stock"]
    ).apply(round_up_non_negative)

    assert (reorder_candidates["recommended_order_qty"] >= 0).all(), (
        "Recommended order quantity must not be negative."
    )

    reorder_candidates["priority"] = reorder_candidates.apply(assign_priority, axis=1)
    reorder_candidates["reason"] = reorder_candidates.apply(build_reason, axis=1)

    return reorder_candidates[
        [
            "product_id",
            "product_name",
            "category",
            "current_stock",
            "reorder_level",
            "avg_daily_sales_30d",
            "days_of_stock_remaining",
            "gross_margin_percent",
            "recommended_order_qty",
            "priority",
            "reason",
        ]
    ].sort_values(["priority", "recommended_order_qty"], ascending=[True, False])


def prepare_inventory(inventory_summary: pd.DataFrame) -> pd.DataFrame:
    inventory = inventory_summary.copy()
    numeric_columns = ["current_stock", "reorder_level", "avg_daily_sales_30d", "days_of_stock_remaining"]
    for column in numeric_columns:
        inventory[column] = pd.to_numeric(inventory[column], errors="coerce")

    inventory["current_stock"] = inventory["current_stock"].fillna(0)
    inventory["reorder_level"] = inventory["reorder_level"].fillna(0)
    inventory["avg_daily_sales_30d"] = inventory["avg_daily_sales_30d"].fillna(0)
    inventory["fast_moving"] = inventory["fast_moving"].astype("string").str.lower().eq("true")
    return inventory


def prepare_profit(product_profit_summary: pd.DataFrame) -> pd.DataFrame:
    profit = product_profit_summary[["product_id", "gross_margin_percent"]].copy()
    profit["gross_margin_percent"] = pd.to_numeric(profit["gross_margin_percent"], errors="coerce")
    return profit


def prepare_product_lookup(products: pd.DataFrame, suppliers: pd.DataFrame | None) -> pd.DataFrame:
    product_lookup = products[["product_id", "supplier_id"]].copy()

    if suppliers is None or suppliers.empty:
        product_lookup["lead_time_days"] = 0
        return product_lookup[["product_id", "lead_time_days"]]

    supplier_lookup = suppliers[["supplier_id", "lead_time_days"]].copy()
    supplier_lookup["lead_time_days"] = pd.to_numeric(supplier_lookup["lead_time_days"], errors="coerce")
    product_lookup = product_lookup.merge(supplier_lookup, on="supplier_id", how="left")
    return product_lookup[["product_id", "lead_time_days"]]


def round_up_non_negative(value: float) -> int:
    if pd.isna(value):
        return 0
    return max(0, math.ceil(value))


def assign_priority(row: pd.Series) -> str:
    low_stock = row["current_stock"] <= row["reorder_level"]
    fast_moving = bool(row.get("fast_moving", False))

    if row["stock_status"] == "OUT_OF_STOCK" or (fast_moving and low_stock):
        return "HIGH"
    if low_stock:
        return "MEDIUM"
    return "LOW"


def build_reason(row: pd.Series) -> str:
    low_stock = row["current_stock"] <= row["reorder_level"]
    fast_moving = bool(row.get("fast_moving", False))
    days_remaining = row["days_of_stock_remaining"]

    if row["stock_status"] == "OUT_OF_STOCK":
        if fast_moving:
            return "Product is out of stock and has strong recent sales."
        return "Product is out of stock and should be replenished."

    if low_stock and fast_moving:
        return "Current stock is below reorder level and product has strong recent sales."

    if low_stock:
        return "Current stock is at or below reorder level."

    if pd.notna(days_remaining):
        return "Product may run low before the next supplier lead time plus safety buffer."

    return "Product is close to reorder level and should be reviewed."


def load_processed_inputs(
    processed_data_dir: Path = PROCESSED_DATA_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    inventory_summary = pd.read_csv(processed_data_dir / "inventory_summary.csv")
    product_profit_summary = pd.read_csv(processed_data_dir / "product_profit_summary.csv")
    products = pd.read_csv(processed_data_dir / "products.csv")
    sales = pd.read_csv(processed_data_dir / "sales.csv")
    suppliers = pd.read_csv(processed_data_dir / "suppliers.csv")
    return inventory_summary, product_profit_summary, products, sales, suppliers


def main() -> None:
    print("Calculating reorder recommendations...")

    inventory_summary, product_profit_summary, products, sales, suppliers = load_processed_inputs()
    recommendations = calculate_reorder_recommendations(
        inventory_summary=inventory_summary,
        product_profit_summary=product_profit_summary,
        products=products,
        sales=sales,
        suppliers=suppliers,
    )

    assert (recommendations["recommended_order_qty"] >= 0).all(), (
        "Recommended order quantity must not be negative."
    )

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    recommendations.to_csv(REORDER_OUTPUT_PATH, index=False)
    print(f"Saved reorder recommendations: {REORDER_OUTPUT_PATH}")

    load_table(recommendations, "reorder_recommendations", DATABASE_PATH, if_exists="replace")
    print(f"Updated SQLite table: reorder_recommendations in {DATABASE_PATH}")
    print(f"Products recommended for reorder: {len(recommendations):,}")

    if not recommendations.empty:
        priority_counts = recommendations["priority"].value_counts().to_dict()
        print(f"Priority counts: {priority_counts}")


if __name__ == "__main__":
    main()
