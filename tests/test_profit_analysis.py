import sys
from pathlib import Path

import pandas as pd


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from profit_analysis import calculate_product_profit


def test_revenue_calculation_is_correct():
    products = pd.DataFrame(
        [{"product_id": "P001", "product_name": "Ball Pen", "category": "Writing", "cost_price": 60}]
    )
    sales = pd.DataFrame([{"product_id": "P001", "quantity": 2, "selling_price": 100}])

    result = calculate_product_profit(products, sales)

    assert result.iloc[0]["total_revenue"] == 200


def test_gross_profit_calculation_is_correct():
    products = pd.DataFrame(
        [{"product_id": "P001", "product_name": "Ball Pen", "category": "Writing", "cost_price": 60}]
    )
    sales = pd.DataFrame([{"product_id": "P001", "quantity": 2, "selling_price": 100}])

    result = calculate_product_profit(products, sales)

    assert result.iloc[0]["gross_profit"] == 80


def test_margin_percentage_calculation_is_correct():
    products = pd.DataFrame(
        [{"product_id": "P001", "product_name": "Ball Pen", "category": "Writing", "cost_price": 60}]
    )
    sales = pd.DataFrame([{"product_id": "P001", "quantity": 2, "selling_price": 100}])

    result = calculate_product_profit(products, sales)

    assert result.iloc[0]["gross_margin_percent"] == 40
