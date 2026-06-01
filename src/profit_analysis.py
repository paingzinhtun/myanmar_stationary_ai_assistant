from __future__ import annotations

from pathlib import Path

import pandas as pd

from load import DATABASE_PATH, load_table


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

PRODUCT_PROFIT_OUTPUT_PATH = PROCESSED_DATA_DIR / "product_profit_summary.csv"
CATEGORY_PROFIT_OUTPUT_PATH = PROCESSED_DATA_DIR / "category_profit_summary.csv"
BUSINESS_SUMMARY_OUTPUT_PATH = PROCESSED_DATA_DIR / "business_summary.csv"


def calculate_product_profit(products: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    products_clean = prepare_products(products)
    sales_clean = prepare_sales(sales)

    sales_summary = (
        sales_clean.groupby("product_id", as_index=False)
        .agg(total_quantity_sold=("quantity", "sum"), total_revenue=("revenue", "sum"))
    )

    product_profit = products_clean.merge(sales_summary, on="product_id", how="left")
    product_profit["total_quantity_sold"] = product_profit["total_quantity_sold"].fillna(0)
    product_profit["total_revenue"] = product_profit["total_revenue"].fillna(0)
    product_profit["estimated_total_cost"] = product_profit["total_quantity_sold"] * product_profit["cost_price"]
    product_profit["gross_profit"] = product_profit["total_revenue"] - product_profit["estimated_total_cost"]
    product_profit["gross_margin_percent"] = calculate_margin_percent(
        product_profit["gross_profit"],
        product_profit["total_revenue"],
    )

    return product_profit[
        [
            "product_id",
            "product_name",
            "category",
            "total_quantity_sold",
            "total_revenue",
            "estimated_total_cost",
            "gross_profit",
            "gross_margin_percent",
        ]
    ].sort_values("gross_profit", ascending=False)


def calculate_category_profit(products: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    product_profit = calculate_product_profit(products, sales)

    category_profit = (
        product_profit.groupby("category", as_index=False)
        .agg(
            total_quantity_sold=("total_quantity_sold", "sum"),
            total_revenue=("total_revenue", "sum"),
            estimated_total_cost=("estimated_total_cost", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
        .sort_values("gross_profit", ascending=False)
    )
    category_profit["gross_margin_percent"] = calculate_margin_percent(
        category_profit["gross_profit"],
        category_profit["total_revenue"],
    )

    return category_profit[
        [
            "category",
            "total_quantity_sold",
            "total_revenue",
            "estimated_total_cost",
            "gross_profit",
            "gross_margin_percent",
        ]
    ]


def calculate_business_summary(
    products: pd.DataFrame,
    sales: pd.DataFrame,
    expenses: pd.DataFrame,
) -> pd.DataFrame:
    product_profit = calculate_product_profit(products, sales)
    expenses_clean = expenses.copy()
    expenses_clean["amount"] = pd.to_numeric(expenses_clean["amount"], errors="coerce").fillna(0)

    total_revenue = product_profit["total_revenue"].sum()
    total_gross_profit = product_profit["gross_profit"].sum()
    total_expenses = expenses_clean["amount"].sum()
    estimated_net_profit = total_gross_profit - total_expenses

    return pd.DataFrame(
        [
            {
                "total_revenue": total_revenue,
                "total_gross_profit": total_gross_profit,
                "total_expenses": total_expenses,
                "estimated_net_profit": estimated_net_profit,
            }
        ]
    )


def prepare_products(products: pd.DataFrame) -> pd.DataFrame:
    products_clean = products.copy()
    products_clean["cost_price"] = pd.to_numeric(products_clean["cost_price"], errors="coerce").fillna(0)
    return products_clean[["product_id", "product_name", "category", "cost_price"]]


def prepare_sales(sales: pd.DataFrame) -> pd.DataFrame:
    sales_clean = sales.copy()
    sales_clean["quantity"] = pd.to_numeric(sales_clean["quantity"], errors="coerce").fillna(0)
    sales_clean["selling_price"] = pd.to_numeric(sales_clean["selling_price"], errors="coerce").fillna(0)

    if "revenue" not in sales_clean.columns:
        sales_clean["revenue"] = sales_clean["quantity"] * sales_clean["selling_price"]
    else:
        sales_clean["revenue"] = pd.to_numeric(sales_clean["revenue"], errors="coerce").fillna(
            sales_clean["quantity"] * sales_clean["selling_price"]
        )

    return sales_clean[["product_id", "quantity", "revenue"]]


def calculate_margin_percent(gross_profit: pd.Series, total_revenue: pd.Series) -> pd.Series:
    margin = pd.Series(0.0, index=total_revenue.index)
    valid_revenue = total_revenue > 0
    margin.loc[valid_revenue] = (gross_profit.loc[valid_revenue] / total_revenue.loc[valid_revenue]) * 100
    return margin.round(2)


def load_processed_inputs(processed_data_dir: Path = PROCESSED_DATA_DIR) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    products = pd.read_csv(processed_data_dir / "products.csv")
    sales = pd.read_csv(processed_data_dir / "sales.csv")
    expenses = pd.read_csv(processed_data_dir / "expenses.csv")
    return products, sales, expenses


def save_outputs(
    product_profit: pd.DataFrame,
    category_profit: pd.DataFrame,
    business_summary: pd.DataFrame,
) -> None:
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    product_profit.to_csv(PRODUCT_PROFIT_OUTPUT_PATH, index=False)
    category_profit.to_csv(CATEGORY_PROFIT_OUTPUT_PATH, index=False)
    business_summary.to_csv(BUSINESS_SUMMARY_OUTPUT_PATH, index=False)


def load_outputs_to_sqlite(
    product_profit: pd.DataFrame,
    category_profit: pd.DataFrame,
    business_summary: pd.DataFrame,
) -> None:
    load_table(product_profit, "product_profit_summary", DATABASE_PATH, if_exists="replace")
    load_table(category_profit, "category_profit_summary", DATABASE_PATH, if_exists="replace")
    load_table(business_summary, "business_summary", DATABASE_PATH, if_exists="replace")


def main() -> None:
    print("Calculating profit analysis...")

    products, sales, expenses = load_processed_inputs()
    print(f"Loaded products: {len(products):,} rows")
    print(f"Loaded sales: {len(sales):,} rows")
    print(f"Loaded expenses: {len(expenses):,} rows")

    product_profit = calculate_product_profit(products, sales)
    category_profit = calculate_category_profit(products, sales)
    business_summary = calculate_business_summary(products, sales, expenses)

    save_outputs(product_profit, category_profit, business_summary)
    print(f"Saved product profit summary: {PRODUCT_PROFIT_OUTPUT_PATH}")
    print(f"Saved category profit summary: {CATEGORY_PROFIT_OUTPUT_PATH}")
    print(f"Saved business summary: {BUSINESS_SUMMARY_OUTPUT_PATH}")

    load_outputs_to_sqlite(product_profit, category_profit, business_summary)
    print("Updated SQLite tables: product_profit_summary, category_profit_summary, business_summary")
    print(f"SQLite database: {DATABASE_PATH}")

    summary_row = business_summary.iloc[0]
    print("Business summary")
    print(f"  Total revenue: {summary_row['total_revenue']:,.0f} MMK")
    print(f"  Total gross profit: {summary_row['total_gross_profit']:,.0f} MMK")
    print(f"  Total expenses: {summary_row['total_expenses']:,.0f} MMK")
    print(f"  Estimated net profit: {summary_row['estimated_net_profit']:,.0f} MMK")


if __name__ == "__main__":
    main()
