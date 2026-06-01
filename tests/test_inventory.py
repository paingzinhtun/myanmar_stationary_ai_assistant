import sys
from pathlib import Path

import pandas as pd


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from inventory import calculate_inventory_summary


def test_current_stock_equals_opening_plus_purchases_minus_sales():
    products = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Ball Pen",
                "category": "Writing",
                "opening_stock": 10,
                "reorder_level": 5,
                "cost_price": 300,
            }
        ]
    )
    sales = pd.DataFrame([{"product_id": "P001", "date": "2026-03-01", "quantity": 4}])
    purchases = pd.DataFrame([{"product_id": "P001", "quantity": 8}])

    result = calculate_inventory_summary(products, sales, purchases)

    assert result.loc[0, "current_stock"] == 14


def test_low_stock_status_works():
    products = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Notebook",
                "category": "Paper",
                "opening_stock": 5,
                "reorder_level": 5,
                "cost_price": 700,
            }
        ]
    )
    sales = pd.DataFrame(columns=["product_id", "date", "quantity"])
    purchases = pd.DataFrame(columns=["product_id", "quantity"])

    result = calculate_inventory_summary(products, sales, purchases)

    assert result.loc[0, "stock_status"] == "LOW_STOCK"


def test_out_of_stock_status_works():
    products = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Exam Pad",
                "category": "Exam Supplies",
                "opening_stock": 2,
                "reorder_level": 5,
                "cost_price": 800,
            }
        ]
    )
    sales = pd.DataFrame([{"product_id": "P001", "date": "2026-03-01", "quantity": 2}])
    purchases = pd.DataFrame(columns=["product_id", "quantity"])

    result = calculate_inventory_summary(products, sales, purchases)

    assert result.loc[0, "stock_status"] == "OUT_OF_STOCK"
