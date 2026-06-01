from __future__ import annotations

from typing import Any

import pandas as pd


QualityResult = dict[str, Any]


def make_result(table: str, check_name: str, issue_count: int, message: str) -> QualityResult:
    return {
        "table": table,
        "check_name": check_name,
        "status": "PASS" if issue_count == 0 else "FAIL",
        "issue_count": int(issue_count),
        "message": message,
    }


def is_missing(series: pd.Series) -> pd.Series:
    return series.isna() | series.astype("string").str.strip().eq("")


def valid_dates(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce").notna()


def numeric_series(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def check_not_null(df: pd.DataFrame, table: str, column: str) -> QualityResult:
    issue_count = is_missing(df[column]).sum()
    return make_result(
        table,
        f"{column} not null",
        issue_count,
        f"{column} must not be null or blank.",
    )


def check_unique(df: pd.DataFrame, table: str, column: str) -> QualityResult:
    values = df[column].astype("string").str.strip()
    issue_count = values[values.notna() & values.duplicated(keep=False)].shape[0]
    return make_result(
        table,
        f"{column} unique",
        issue_count,
        f"{column} must be unique.",
    )


def check_positive(df: pd.DataFrame, table: str, column: str) -> QualityResult:
    values = numeric_series(df[column])
    issue_count = (values.isna() | (values <= 0)).sum()
    return make_result(
        table,
        f"{column} greater than 0",
        issue_count,
        f"{column} must be a number greater than 0.",
    )


def check_non_negative(df: pd.DataFrame, table: str, column: str) -> QualityResult:
    values = numeric_series(df[column])
    issue_count = (values.isna() | (values < 0)).sum()
    return make_result(
        table,
        f"{column} greater than or equal to 0",
        issue_count,
        f"{column} must be a number greater than or equal to 0.",
    )


def check_valid_date(df: pd.DataFrame, table: str, column: str) -> QualityResult:
    issue_count = (~valid_dates(df[column])).sum()
    return make_result(
        table,
        f"{column} valid date",
        issue_count,
        f"{column} must contain valid dates.",
    )


def check_foreign_key(
    child_df: pd.DataFrame,
    parent_df: pd.DataFrame,
    table: str,
    child_column: str,
    parent_column: str,
    parent_table: str,
) -> QualityResult:
    child_values = child_df[child_column].astype("string").str.strip()
    parent_values = set(parent_df[parent_column].astype("string").str.strip().dropna())
    invalid_values = child_values[~is_missing(child_df[child_column]) & ~child_values.isin(parent_values)]

    return make_result(
        table,
        f"{child_column} exists in {parent_table}",
        invalid_values.shape[0],
        f"{child_column} values must exist in {parent_table}.{parent_column}.",
    )


def validate_products(products: pd.DataFrame) -> list[QualityResult]:
    table = "products"
    results = [
        check_not_null(products, table, "product_id"),
        check_unique(products, table, "product_id"),
        check_not_null(products, table, "product_name"),
        check_not_null(products, table, "category"),
        check_positive(products, table, "cost_price"),
        check_positive(products, table, "selling_price"),
    ]

    cost_price = numeric_series(products["cost_price"])
    selling_price = numeric_series(products["selling_price"])
    issue_count = (selling_price.isna() | cost_price.isna() | (selling_price <= cost_price)).sum()
    results.append(
        make_result(
            table,
            "selling_price greater than cost_price",
            issue_count,
            "selling_price should be greater than cost_price.",
        )
    )

    results.extend(
        [
            check_non_negative(products, table, "reorder_level"),
            check_non_negative(products, table, "opening_stock"),
        ]
    )
    return results


def validate_sales(sales: pd.DataFrame, products: pd.DataFrame) -> list[QualityResult]:
    table = "sales"
    return [
        check_not_null(sales, table, "sale_id"),
        check_not_null(sales, table, "product_id"),
        check_valid_date(sales, table, "date"),
        check_positive(sales, table, "quantity"),
        check_positive(sales, table, "selling_price"),
        check_foreign_key(sales, products, table, "product_id", "product_id", "products"),
    ]


def validate_purchases(
    purchases: pd.DataFrame,
    products: pd.DataFrame,
    suppliers: pd.DataFrame,
) -> list[QualityResult]:
    table = "purchases"
    return [
        check_not_null(purchases, table, "purchase_id"),
        check_not_null(purchases, table, "product_id"),
        check_not_null(purchases, table, "supplier_id"),
        check_valid_date(purchases, table, "date"),
        check_positive(purchases, table, "quantity"),
        check_positive(purchases, table, "cost_price"),
        check_foreign_key(purchases, products, table, "product_id", "product_id", "products"),
        check_foreign_key(purchases, suppliers, table, "supplier_id", "supplier_id", "suppliers"),
    ]


def validate_expenses(expenses: pd.DataFrame) -> list[QualityResult]:
    table = "expenses"
    return [
        check_not_null(expenses, table, "expense_id"),
        check_valid_date(expenses, table, "date"),
        check_positive(expenses, table, "amount"),
    ]


def run_all_quality_checks(
    products: pd.DataFrame,
    suppliers: pd.DataFrame,
    customers: pd.DataFrame,
    sales: pd.DataFrame,
    purchases: pd.DataFrame,
    expenses: pd.DataFrame,
) -> dict[str, list[QualityResult]]:
    """Run all data quality checks and return grouped results by table name."""
    return {
        "products": validate_products(products),
        "sales": validate_sales(sales, products),
        "purchases": validate_purchases(purchases, products, suppliers),
        "expenses": validate_expenses(expenses),
    }


def print_quality_report(results: dict[str, list[QualityResult]]) -> None:
    """Print a readable data quality report in the terminal."""
    print("\nData Quality Report")
    print("=" * 80)

    total_checks = 0
    failed_checks = 0

    for table, table_results in results.items():
        print(f"\n{table.upper()}")
        print("-" * 80)

        for result in table_results:
            total_checks += 1
            failed_checks += result["status"] == "FAIL"
            print(
                f"[{result['status']}] "
                f"{result['check_name']} | "
                f"Issues: {result['issue_count']} | "
                f"{result['message']}"
            )

    passed_checks = total_checks - failed_checks
    print("\nSummary")
    print("-" * 80)
    print(f"Total checks: {total_checks}")
    print(f"Passed checks: {passed_checks}")
    print(f"Failed checks: {failed_checks}")
