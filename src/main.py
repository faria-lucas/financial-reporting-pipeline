# Local Orchestration (main.py)
from src.extractors.json_source import JsonSource
from src.extractors.xml_source import XmlSource
from src.extractors.excel_source import ExcelSource
from src.utils.dataframe import sales_to_dataframe
from src.validators.sales_validator import validate_sales
from src.loaders.silver_loader import save_to_silver
from src.aggregations.gold_aggregations import generate_gold_tables
from src.loaders.bronze_loader import upload_raw_file




def run():
    sources = [
        JsonSource("data/landing/ecommerce_sales.json"),
        XmlSource("data/landing/legacy_sales.xml"),
        ExcelSource("data/landing/store_sales.xlsx"),
    ]

    all_sales = []

    for source in sources:
        all_sales.extend(source.extract())

    df = sales_to_dataframe(all_sales)

    validate_sales(df)
    save_to_silver(df, "data/silver/sales.parquet")
    generate_gold_tables(
    silver_path="data/silver/sales.parquet",
    gold_output_dir="data/gold",
)

    raw_files = [
        "data/landing/ecommerce_sales.json",
        "data/landing/legacy_sales.xml",
        "data/landing/store_sales.xlsx",
    ]

    for file in raw_files:
        upload_raw_file(file, bucket="bronze-sales")

    print(df.head())


if __name__ == "__main__":
    run()
