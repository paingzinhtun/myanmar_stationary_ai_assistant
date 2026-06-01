from __future__ import annotations

import re

import pandas as pd


CATEGORY_MAPPING = {
    "writing": "Writing",
    "paper": "Paper",
    "office supplies": "Office Supplies",
    "school supplies": "School Supplies",
    "art supplies": "Art Supplies",
    "filing": "Filing",
    "accessories": "Accessories",
    "exam supplies": "Exam Supplies",
    "printing supplies": "Printing Supplies",
    "gift & packaging": "Gift & Packaging",
    "gift and packaging": "Gift & Packaging",
}


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned.columns = [
        re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", column.strip().lower())).strip("_")
        for column in cleaned.columns
    ]
    return cleaned


def strip_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    text_columns = cleaned.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string").str.strip()
    return cleaned


def standardize_product_name(value: object) -> object:
    if pd.isna(value):
        return value
    return re.sub(r"\s+", " ", str(value).strip()).title()


def standardize_category(value: object) -> object:
    if pd.isna(value):
        return value
    normalized = re.sub(r"\s+", " ", str(value).strip().lower())
    return CATEGORY_MAPPING.get(normalized, normalized.title())


def parse_date_column(df: pd.DataFrame, column: str = "date") -> pd.DataFrame:
    cleaned = df.copy()
    cleaned[column] = pd.to_datetime(cleaned[column], errors="coerce").dt.date
    return cleaned


def clean_base(df: pd.DataFrame) -> pd.DataFrame:
    return strip_text_columns(clean_column_names(df))


def transform_products(products: pd.DataFrame) -> pd.DataFrame:
    cleaned = clean_base(products)
    cleaned["product_name"] = cleaned["product_name"].apply(standardize_product_name)
    cleaned["category"] = cleaned["category"].apply(standardize_category)

    numeric_columns = ["cost_price", "selling_price", "reorder_level", "opening_stock"]
    for column in numeric_columns:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned["estimated_margin"] = cleaned["selling_price"] - cleaned["cost_price"]
    cleaned["margin_percentage"] = (
        (cleaned["estimated_margin"] / cleaned["selling_price"]) * 100
    ).round(2)
    return cleaned


def transform_suppliers(suppliers: pd.DataFrame) -> pd.DataFrame:
    cleaned = clean_base(suppliers)
    cleaned["lead_time_days"] = pd.to_numeric(cleaned["lead_time_days"], errors="coerce")
    return cleaned


def transform_customers(customers: pd.DataFrame) -> pd.DataFrame:
    return clean_base(customers)


def transform_sales(sales: pd.DataFrame) -> pd.DataFrame:
    cleaned = clean_base(sales)
    cleaned = parse_date_column(cleaned, "date")
    cleaned["customer_id"] = cleaned["customer_id"].fillna("WALK_IN")
    cleaned.loc[cleaned["customer_id"].astype("string").str.strip().eq(""), "customer_id"] = "WALK_IN"

    cleaned["quantity"] = pd.to_numeric(cleaned["quantity"], errors="coerce")
    cleaned["selling_price"] = pd.to_numeric(cleaned["selling_price"], errors="coerce")
    cleaned["revenue"] = cleaned["quantity"] * cleaned["selling_price"]
    return cleaned


def transform_purchases(purchases: pd.DataFrame) -> pd.DataFrame:
    cleaned = clean_base(purchases)
    cleaned = parse_date_column(cleaned, "date")
    cleaned["quantity"] = pd.to_numeric(cleaned["quantity"], errors="coerce")
    cleaned["cost_price"] = pd.to_numeric(cleaned["cost_price"], errors="coerce")
    cleaned["total_cost"] = cleaned["quantity"] * cleaned["cost_price"]
    return cleaned


def transform_expenses(expenses: pd.DataFrame) -> pd.DataFrame:
    cleaned = clean_base(expenses)
    cleaned = parse_date_column(cleaned, "date")
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    return cleaned


def transform_all(raw_data: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {
        "products": transform_products(raw_data["products"]),
        "suppliers": transform_suppliers(raw_data["suppliers"]),
        "customers": transform_customers(raw_data["customers"]),
        "sales": transform_sales(raw_data["sales"]),
        "purchases": transform_purchases(raw_data["purchases"]),
        "expenses": transform_expenses(raw_data["expenses"]),
    }
