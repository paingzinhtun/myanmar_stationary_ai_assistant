from __future__ import annotations

from pathlib import Path

import pandas as pd

from load import DATABASE_PATH, load_table


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
INVENTORY_OUTPUT_PATH = PROCESSED_DATA_DIR / "inventory_summary.csv"

SLOW_MOVING_THRESHOLD_30D = 5
FAST_MOVING_THRESHOLD_30D = 50


def calculate_inventory_summary(
    products: pd.DataFrame,
    sales: pd.DataFrame,
    purchases: pd.DataFrame,
) -> pd.DataFrame:
    products_clean = products.copy()
    sales_clean = sales.copy()
    purchases_clean = purchases.copy()

    products_clean["opening_stock"] = pd.to_numeric(products_clean["opening_stock"], errors="coerce").fillna(0)
    products_clean["reorder_level"] = pd.to_numeric(products_clean["reorder_level"], errors="coerce").fillna(0)
    products_clean["cost_price"] = pd.to_numeric(products_clean["cost_price"], errors="coerce").fillna(0)

    sales_clean["quantity"] = pd.to_numeric(sales_clean["quantity"], errors="coerce").fillna(0)
    purchases_clean["quantity"] = pd.to_numeric(purchases_clean["quantity"], errors="coerce").fillna(0)

    stock_out = (
        sales_clean.groupby("product_id", as_index=False)["quantity"]
        .sum()
        .rename(columns={"quantity": "stock_out"})
    )
    stock_in = (
        purchases_clean.groupby("product_id", as_index=False)["quantity"]
        .sum()
        .rename(columns={"quantity": "stock_in"})
    )

    summary = products_clean[
        ["product_id", "product_name", "category", "opening_stock", "reorder_level", "cost_price"]
    ].merge(stock_in, on="product_id", how="left")
    summary = summary.merge(stock_out, on="product_id", how="left")
    summary["stock_in"] = summary["stock_in"].fillna(0)
    summary["stock_out"] = summary["stock_out"].fillna(0)
    summary["current_stock"] = summary["opening_stock"] + summary["stock_in"] - summary["stock_out"]

    summary["stock_status"] = "HEALTHY"
    summary.loc[summary["current_stock"] <= 0, "stock_status"] = "OUT_OF_STOCK"
    summary.loc[
        (summary["current_stock"] > 0) & (summary["current_stock"] <= summary["reorder_level"]),
        "stock_status",
    ] = "LOW_STOCK"

    last_30_day_sales = calculate_last_30_day_sales(sales_clean)
    summary = summary.merge(last_30_day_sales, on="product_id", how="left")
    summary["sales_qty_30d"] = pd.to_numeric(summary["sales_qty_30d"], errors="coerce").fillna(0)
    summary["avg_daily_sales_30d"] = (summary["sales_qty_30d"] / 30).round(2)
    summary["days_of_stock_remaining"] = summary.apply(calculate_days_of_stock_remaining, axis=1)
    summary["slow_moving"] = summary["sales_qty_30d"] < SLOW_MOVING_THRESHOLD_30D
    summary["fast_moving"] = summary["sales_qty_30d"] > FAST_MOVING_THRESHOLD_30D
    summary["stock_value"] = summary["current_stock"] * summary["cost_price"]

    return summary[
        [
            "product_id",
            "product_name",
            "category",
            "opening_stock",
            "stock_in",
            "stock_out",
            "current_stock",
            "reorder_level",
            "stock_status",
            "avg_daily_sales_30d",
            "days_of_stock_remaining",
            "slow_moving",
            "fast_moving",
            "stock_value",
        ]
    ]


def calculate_last_30_day_sales(sales: pd.DataFrame) -> pd.DataFrame:
    if sales.empty:
        return pd.DataFrame(columns=["product_id", "sales_qty_30d"])

    sales_with_dates = sales.copy()
    sales_with_dates["date"] = pd.to_datetime(sales_with_dates["date"], errors="coerce")
    max_sale_date = sales_with_dates["date"].max()

    if pd.isna(max_sale_date):
        return pd.DataFrame(columns=["product_id", "sales_qty_30d"])

    window_start = max_sale_date - pd.Timedelta(days=29)
    recent_sales = sales_with_dates[sales_with_dates["date"].between(window_start, max_sale_date)]

    return (
        recent_sales.groupby("product_id", as_index=False)["quantity"]
        .sum()
        .rename(columns={"quantity": "sales_qty_30d"})
    )


def calculate_days_of_stock_remaining(row: pd.Series) -> float | None:
    avg_daily_sales = row["avg_daily_sales_30d"]
    current_stock = row["current_stock"]

    if pd.isna(avg_daily_sales) or avg_daily_sales <= 0:
        return None
    if current_stock <= 0:
        return 0.0
    return round(current_stock / avg_daily_sales, 1)


def load_processed_inputs(processed_data_dir: Path = PROCESSED_DATA_DIR) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    products = pd.read_csv(processed_data_dir / "products.csv")
    sales = pd.read_csv(processed_data_dir / "sales.csv")
    purchases = pd.read_csv(processed_data_dir / "purchases.csv")
    return products, sales, purchases


def main() -> None:
    print("Calculating inventory summary...")

    products, sales, purchases = load_processed_inputs()
    inventory_summary = calculate_inventory_summary(products, sales, purchases)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    inventory_summary.to_csv(INVENTORY_OUTPUT_PATH, index=False)
    print(f"Saved inventory summary CSV: {INVENTORY_OUTPUT_PATH}")

    load_table(inventory_summary, "inventory_summary", DATABASE_PATH, if_exists="replace")
    print(f"Updated SQLite table: inventory_summary in {DATABASE_PATH}")
    print(f"Products analyzed: {len(inventory_summary):,}")


if __name__ == "__main__":
    main()
