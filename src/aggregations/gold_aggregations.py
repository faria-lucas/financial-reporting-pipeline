import duckdb
from pathlib import Path


def generate_gold_tables(
    silver_path: str,
    gold_output_dir: str = "data/gold",
):
    Path(gold_output_dir).mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()

    # Vendas por dia e canal
    con.execute(f"""
        COPY (
            SELECT
                sale_date,
                channel,
                COUNT(*) AS total_sales,
                SUM(sale_value) AS total_revenue
            FROM read_parquet('{silver_path}')
            GROUP BY sale_date, channel
            ORDER BY sale_date, channel
        )
        TO '{gold_output_dir}/sales_by_day_channel.parquet'
        (FORMAT PARQUET);
    """)

    # Receita por produto
    con.execute(f"""
        COPY (
            SELECT
                product,
                SUM(quantity) AS total_units,
                SUM(sale_value) AS total_revenue
            FROM read_parquet('{silver_path}')
            GROUP BY product
            ORDER BY total_revenue DESC
        )
        TO '{gold_output_dir}/revenue_by_product.parquet'
        (FORMAT PARQUET);
    """)

    con.close()

    print("Gold layer generated successfully")
