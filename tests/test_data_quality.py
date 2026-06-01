import sys
from pathlib import Path

import pandas as pd


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from data_quality import validate_products, validate_sales


def test_detects_negative_quantity():
    products = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Ball Pen",
                "category": "Writing",
                "cost_price": 300,
                "selling_price": 500,
                "reorder_level": 5,
                "opening_stock": 20,
            }
        ]
    )
    sales = pd.DataFrame(
        [
            {
                "sale_id": "S001",
                "date": "2026-03-01",
                "product_id": "P001",
                "quantity": -2,
                "selling_price": 500,
            }
        ]
    )

    results = validate_sales(sales, products)
    quantity_check = next(result for result in results if result["check_name"] == "quantity greater than 0")

    assert quantity_check["status"] == "FAIL"
    assert quantity_check["issue_count"] == 1


def test_detects_missing_product_id():
    products = pd.DataFrame(
        [
            {
                "product_id": "",
                "product_name": "A4 Paper",
                "category": "Paper",
                "cost_price": 5000,
                "selling_price": 6500,
                "reorder_level": 10,
                "opening_stock": 40,
            }
        ]
    )

    results = validate_products(products)
    product_id_check = next(result for result in results if result["check_name"] == "product_id not null")

    assert product_id_check["status"] == "FAIL"
    assert product_id_check["issue_count"] == 1


def test_detects_invalid_product_reference_in_sales():
    products = pd.DataFrame(
        [
            {
                "product_id": "P001",
                "product_name": "Notebook",
                "category": "Paper",
                "cost_price": 700,
                "selling_price": 1000,
                "reorder_level": 5,
                "opening_stock": 20,
            }
        ]
    )
    sales = pd.DataFrame(
        [
            {
                "sale_id": "S001",
                "date": "2026-03-01",
                "product_id": "P999",
                "quantity": 1,
                "selling_price": 1000,
            }
        ]
    )

    results = validate_sales(sales, products)
    reference_check = next(result for result in results if result["check_name"] == "product_id exists in products")

    assert reference_check["status"] == "FAIL"
    assert reference_check["issue_count"] == 1
