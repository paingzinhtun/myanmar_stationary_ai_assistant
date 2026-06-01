from __future__ import annotations

from pathlib import Path

from data_quality import print_quality_report, run_all_quality_checks
from extract import PROJECT_ROOT, extract_all
from load import DATABASE_PATH, TABLE_MAPPING, load_all
from transform import transform_all


PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def save_processed_csvs(transformed_data: dict, processed_data_dir: Path = PROCESSED_DATA_DIR) -> None:
    processed_data_dir.mkdir(parents=True, exist_ok=True)
    for table_name, dataframe in transformed_data.items():
        output_path = processed_data_dir / f"{table_name}.csv"
        dataframe.to_csv(output_path, index=False)


def main() -> None:
    print("Starting ETL pipeline...")

    print("1. Extracting raw CSV files from data/raw/")
    raw_data = extract_all()
    for name, dataframe in raw_data.items():
        print(f"   Loaded {name}: {len(dataframe):,} rows")

    print("2. Cleaning and transforming data")
    transformed_data = transform_all(raw_data)
    for name, dataframe in transformed_data.items():
        print(f"   Transformed {name}: {len(dataframe):,} rows")

    print("3. Running data quality checks")
    quality_results = run_all_quality_checks(
        products=transformed_data["products"],
        suppliers=transformed_data["suppliers"],
        customers=transformed_data["customers"],
        sales=transformed_data["sales"],
        purchases=transformed_data["purchases"],
        expenses=transformed_data["expenses"],
    )
    print_quality_report(quality_results)

    print("4. Saving processed CSV files to data/processed/")
    save_processed_csvs(transformed_data)
    for name in transformed_data:
        print(f"   Saved data/processed/{name}.csv")

    print("5. Loading clean data into SQLite")
    load_all(transformed_data)
    for data_key, table_name in TABLE_MAPPING.items():
        print(f"   Loaded {data_key} into {table_name}")

    print(f"ETL pipeline completed successfully. SQLite database: {DATABASE_PATH}")


if __name__ == "__main__":
    main()
