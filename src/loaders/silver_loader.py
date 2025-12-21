import duckdb
import pandas as pd
from pathlib import Path


def save_to_silver(df: pd.DataFrame, output_path: str):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()

    con.register("sales_df", df)

    con.execute(f"""
        COPY (
            SELECT
                sale_id,
                sale_date,
                channel,
                product,
                quantity,
                sale_value,
                currency
            FROM sales_df
        )
        TO '{output_path}'
        (FORMAT PARQUET);
    """)

    con.close()

    print(f"Silver data saved to {output_path}")
