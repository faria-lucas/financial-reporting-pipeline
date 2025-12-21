# src/main.py
import argparse

from src.extractors.json_source import JsonSource
from src.extractors.xml_source import XmlSource
from src.extractors.excel_source import ExcelSource
from src.utils.dataframe import sales_to_dataframe
from src.validators.sales_validator import validate_sales
from src.loaders.bronze_loader import upload_raw_file
from src.loaders.silver_loader import save_to_silver_s3
from src.aggregations.gold_aggregations import generate_gold_tables_s3


RAW_FILES = [
    "data/landing/ecommerce_sales.json",
    "data/landing/legacy_sales.xml",
    "data/landing/store_sales.xlsx",
]


def run_silver():
    # Bronze
    for file in RAW_FILES:
        upload_raw_file(file, bucket="bronze-sales")

    # Extract
    sources = [
        JsonSource(RAW_FILES[0]),
        XmlSource(RAW_FILES[1]),
        ExcelSource(RAW_FILES[2]),
    ]

    all_sales = []
    for source in sources:
        all_sales.extend(source.extract())

    df = sales_to_dataframe(all_sales)

    # Validate
    validate_sales(df)

    # Silver
    save_to_silver_s3(
        df=df,
        bucket="silver-sales",
        object_name="sales.parquet",
    )

    print("Silver stage completed")


def run_gold():
    generate_gold_tables_s3(
        silver_bucket="silver-sales",
        silver_key="sales.parquet",
        gold_bucket="gold-sales",
    )

    print("Gold stage completed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stage",
        choices=["silver", "gold"],
        required=True,
    )
    args = parser.parse_args()

    if args.stage == "silver":
        run_silver()
    elif args.stage == "gold":
        run_gold()
