from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

from inventory import calculate_inventory_summary
from load import DATABASE_PATH, load_table
from profit_analysis import (
    calculate_business_summary,
    calculate_category_profit,
    calculate_product_profit,
)
from reorder_engine import calculate_reorder_recommendations


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

REQUIRED_TABLES = [
    "dim_products",
    "dim_suppliers",
    "dim_customers",
    "fact_sales",
    "fact_purchases",
    "fact_expenses",
]


def validate_database(database_path: Path = DATABASE_PATH) -> None:
    if not database_path.exists():
        raise FileNotFoundError(
            f"Database not found: {database_path}. Run `python src/run_etl.py` first."
        )

    with sqlite3.connect(database_path) as connection:
        existing_tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }

    missing_tables = sorted(set(REQUIRED_TABLES) - existing_tables)
    if missing_tables:
        missing_list = ", ".join(missing_tables)
        raise ValueError(
            f"Database is missing required table(s): {missing_list}. Run `python src/run_etl.py` first."
        )


def load_table_from_sqlite(table_name: str, database_path: Path = DATABASE_PATH) -> pd.DataFrame:
    with sqlite3.connect(database_path) as connection:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", connection)


def load_required_tables(database_path: Path = DATABASE_PATH) -> dict[str, pd.DataFrame]:
    return {
        "products": load_table_from_sqlite("dim_products", database_path),
        "suppliers": load_table_from_sqlite("dim_suppliers", database_path),
        "customers": load_table_from_sqlite("dim_customers", database_path),
        "sales": load_table_from_sqlite("fact_sales", database_path),
        "purchases": load_table_from_sqlite("fact_purchases", database_path),
        "expenses": load_table_from_sqlite("fact_expenses", database_path),
    }


def save_analytics_outputs(outputs: dict[str, pd.DataFrame]) -> None:
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, dataframe in outputs.items():
        output_path = PROCESSED_DATA_DIR / f"{name}.csv"
        dataframe.to_csv(output_path, index=False)


def load_analytics_outputs(outputs: dict[str, pd.DataFrame]) -> None:
    for table_name, dataframe in outputs.items():
        load_table(dataframe, table_name, DATABASE_PATH, if_exists="replace")


def print_terminal_report(
    business_summary: pd.DataFrame,
    inventory_summary: pd.DataFrame,
    reorder_recommendations: pd.DataFrame,
) -> None:
    summary = business_summary.iloc[0]
    low_stock_count = (inventory_summary["stock_status"] == "LOW_STOCK").sum()
    out_of_stock_count = (inventory_summary["stock_status"] == "OUT_OF_STOCK").sum()
    high_priority_count = (reorder_recommendations["priority"] == "HIGH").sum()

    print("\nAnalytics Report")
    print("=" * 72)
    print(f"Total revenue: {summary['total_revenue']:,.0f} MMK")
    print(f"Gross profit: {summary['total_gross_profit']:,.0f} MMK")
    print(f"Estimated net profit: {summary['estimated_net_profit']:,.0f} MMK")
    print(f"Low-stock products: {low_stock_count:,}")
    print(f"Out-of-stock products: {out_of_stock_count:,}")
    print(f"High-priority reorder items: {high_priority_count:,}")
    print("=" * 72)


def main() -> int:
    print("Starting analytics runner...")

    try:
        validate_database()
        print(f"Connected to SQLite database: {DATABASE_PATH}")

        print("Loading required database tables...")
        data = load_required_tables()
        for name, dataframe in data.items():
            print(f"  Loaded {name}: {len(dataframe):,} rows")

        print("Calculating inventory summary...")
        inventory_summary = calculate_inventory_summary(
            data["products"],
            data["sales"],
            data["purchases"],
        )

        print("Calculating profit summaries...")
        product_profit_summary = calculate_product_profit(data["products"], data["sales"])
        category_profit_summary = calculate_category_profit(data["products"], data["sales"])
        business_summary = calculate_business_summary(data["products"], data["sales"], data["expenses"])

        print("Calculating reorder recommendations...")
        reorder_recommendations = calculate_reorder_recommendations(
            inventory_summary=inventory_summary,
            product_profit_summary=product_profit_summary,
            products=data["products"],
            sales=data["sales"],
            suppliers=data["suppliers"],
        )

        outputs = {
            "inventory_summary": inventory_summary,
            "product_profit_summary": product_profit_summary,
            "category_profit_summary": category_profit_summary,
            "business_summary": business_summary,
            "reorder_recommendations": reorder_recommendations,
        }

        print("Saving analytics CSV outputs to data/processed/...")
        save_analytics_outputs(outputs)
        for name in outputs:
            print(f"  Saved data/processed/{name}.csv")

        print("Loading analytics outputs back into SQLite...")
        load_analytics_outputs(outputs)
        for table_name in outputs:
            print(f"  Loaded table: {table_name}")

        print_terminal_report(business_summary, inventory_summary, reorder_recommendations)
        print("Analytics runner completed successfully.")
        return 0

    except (FileNotFoundError, ValueError, sqlite3.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
