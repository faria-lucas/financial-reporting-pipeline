import duckdb
import tempfile
import os
import pandas as pd

from src.storage.s3_client import get_s3_client


def save_to_silver_s3(
    df: pd.DataFrame,
    bucket: str,
    object_name: str,
) -> None:
    """
    Persist validated data to the Silver layer in S3-compatible storage (MinIO),
    using Parquet format.
    """
    s3 = get_s3_client()

    # 1. Create temp file path (closed)
    fd, parquet_path = tempfile.mkstemp(suffix=".parquet")
    os.close(fd)

    try:
        # 2. Write Parquet with DuckDB
        con = duckdb.connect()
        con.register("sales_df", df)

        con.execute(
            """
            COPY (
                SELECT *
                FROM sales_df
            )
            TO ?
            (FORMAT PARQUET);
            """,
            [parquet_path],
        )

        con.close()

        # 3. Upload to MinIO
        s3.upload_file(
            Filename=parquet_path,
            Bucket=bucket,
            Key=object_name,
        )

    finally:
        os.remove(parquet_path)

    print(f"Silver layer written to s3://{bucket}/{object_name}")
