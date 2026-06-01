import sys
from pathlib import Path

import pandas as pd


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reorder_engine import calculate_reorder_recommendations


def base_profit() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"product_id": "P001", "gross_margin_percent": 40},
            {"product_id": "P002", "gross_margin_percent": 35},
        ]
    )


def base_products() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"product_id": "P001", "supplier_id": "SUP001"},
            {"product_id": "P002", "supplier_id": "SUP001"},
        ]
    )


def base_suppliers() -> pd.DataFrame:
    return pd.DataFrame([{"supplier_id": "SUP001", "lead_time_days": 5}])


def test_recommended_order_quantity_is_never_negative():
    inventory = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "A4 Paper",
                "category": "Paper",
                "current_stock": 100,
                "reorder_level": 10,
                "stock_status": "HEALTHY",
                "avg_daily_sales_30d": 1,
                "days_of_stock_remaining": 5,
                "fast_moving": False,
            }
        ]
    )

    result = calculate_reorder_recommendations(
        inventory,
        base_profit(),
        base_products(),
        pd.DataFrame(),
        base_suppliers(),
    )

    assert (result["recommended_order_qty"] >= 0).all()


def test_high_priority_is_assigned_to_out_of_stock_products():
    inventory = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Gel Pen",
                "category": "Writing",
                "current_stock": 0,
                "reorder_level": 20,
                "stock_status": "OUT_OF_STOCK",
                "avg_daily_sales_30d": 2,
                "days_of_stock_remaining": 0,
                "fast_moving": False,
            }
        ]
    )

    result = calculate_reorder_recommendations(
        inventory,
        base_profit(),
        base_products(),
        pd.DataFrame(),
        base_suppliers(),
    )

    assert result.loc[0, "priority"] == "HIGH"


def test_low_stock_products_are_included_in_recommendations():
    inventory = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Notebook",
                "category": "Paper",
                "current_stock": 5,
                "reorder_level": 10,
                "stock_status": "LOW_STOCK",
                "avg_daily_sales_30d": 1,
                "days_of_stock_remaining": 5,
                "fast_moving": False,
            }
        ]
    )

    result = calculate_reorder_recommendations(
        inventory,
        base_profit(),
        base_products(),
        pd.DataFrame(),
        base_suppliers(),
    )

    assert "P001" in result["product_id"].tolist()
