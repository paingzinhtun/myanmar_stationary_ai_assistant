from __future__ import annotations

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def load_csv(file_name: str, raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    file_path = raw_data_dir / file_name
    return pd.read_csv(file_path)


def load_products(raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    return load_csv("products.csv", raw_data_dir)


def load_suppliers(raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    return load_csv("suppliers.csv", raw_data_dir)


def load_customers(raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    return load_csv("customers.csv", raw_data_dir)


def load_sales(raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    return load_csv("sales.csv", raw_data_dir)


def load_purchases(raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    return load_csv("purchases.csv", raw_data_dir)


def load_expenses(raw_data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    return load_csv("expenses.csv", raw_data_dir)


def extract_all(raw_data_dir: Path = RAW_DATA_DIR) -> dict[str, pd.DataFrame]:
    return {
        "products": load_products(raw_data_dir),
        "suppliers": load_suppliers(raw_data_dir),
        "customers": load_customers(raw_data_dir),
        "sales": load_sales(raw_data_dir),
        "purchases": load_purchases(raw_data_dir),
        "expenses": load_expenses(raw_data_dir),
    }
