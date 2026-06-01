from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "retail.db"


TABLE_MAPPING = {
    "products": "dim_products",
    "suppliers": "dim_suppliers",
    "customers": "dim_customers",
    "sales": "fact_sales",
    "purchases": "fact_purchases",
    "expenses": "fact_expenses",
}


def load_table(
    df: pd.DataFrame,
    table_name: str,
    database_path: Path = DATABASE_PATH,
    if_exists: str = "replace",
) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        df.to_sql(table_name, connection, if_exists=if_exists, index=False)


def load_all(
    transformed_data: dict[str, pd.DataFrame],
    database_path: Path = DATABASE_PATH,
    if_exists: str = "replace",
) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        for data_key, table_name in TABLE_MAPPING.items():
            transformed_data[data_key].to_sql(table_name, connection, if_exists=if_exists, index=False)
