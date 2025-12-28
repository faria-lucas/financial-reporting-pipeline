import duckdb
import tempfile
import os

from src.storage.s3_client import get_s3_client


def generate_gold_tables_s3(
    silver_bucket: str,
    silver_key: str,
    gold_bucket: str,
) -> None:
    s3 = get_s3_client()

    with tempfile.TemporaryDirectory() as tmpdir:
        silver_path = os.path.join(tmpdir, "silver.parquet")

        print("silver_path", silver_path)

        # Download Silver
        s3.download_file(
            Bucket=silver_bucket,
            Key=silver_key,
            Filename=silver_path,
        )

        silver_size = os.path.getsize(silver_path)
        print(f"[DEBUG] Silver parquet size: {silver_size} bytes")

        con = duckdb.connect()

        # =====================================================
        # GOLD 1 — Sales by channel
        # =====================================================
        gold_channel_path = os.path.join(tmpdir, "sales_by_channel.parquet")
        print("gold_channel_path", gold_channel_path)

        con.execute(
            f"""
            COPY (
                SELECT
                    channel,
                    COUNT(*) AS total_sales,
                    SUM(quantity) AS total_units,
                    SUM(sale_value) AS total_revenue
                FROM read_parquet('{silver_path}')
                WHERE status = 'completed'
                GROUP BY channel
                ORDER BY total_revenue DESC
            )
            TO '{gold_channel_path}'
            (FORMAT PARQUET);
            """
        )

        s3.upload_file(
            Filename=gold_channel_path,
            Bucket=gold_bucket,
            Key="sales_by_channel.parquet",
        )

        # =====================================================
        # GOLD 2 — Revenue by product
        # =====================================================
        gold_product_path = os.path.join(tmpdir, "revenue_by_product.parquet")
        print("gold_product_path", gold_product_path)

        con.execute(
            f"""
            COPY (
                SELECT
                    product,
                    SUM(quantity) AS total_units,
                    SUM(sale_value) AS total_revenue
                FROM read_parquet('{silver_path}')
                WHERE status = 'completed'
                GROUP BY product
                ORDER BY total_revenue DESC
            )
            TO '{gold_product_path}'
            (FORMAT PARQUET);
            """
        )

        s3.upload_file(
            Filename=gold_product_path,
            Bucket=gold_bucket,
            Key="revenue_by_product.parquet",
        )

        # ===========================================================
        # GOLD 3 — Status by Channel (completed, cancelled, pending)
        # ===========================================================
        gold_status_channel_path = os.path.join(tmpdir, "status_by_channel.parquet")
        print("gold_status_channel_path", gold_status_channel_path)

        con.execute(
            f"""
            COPY (
                SELECT
                   channel,
                   SUM(quantity) FILTER (WHERE status = 'completed') AS total_completed,
                   SUM(quantity) FILTER (WHERE status = 'cancelled') AS total_cancelled,
                   SUM(quantity) FILTER (WHERE status = 'pending') AS total_pending,
                   SUM(quantity) AS total_geral
                FROM read_parquet('{silver_path}')
                GROUP BY channel
                ORDER BY total_geral DESC
            )
            TO '{gold_status_channel_path}'
            (FORMAT PARQUET);
            """
        )

        s3.upload_file(
            Filename=gold_status_channel_path,
            Bucket=gold_bucket,
            Key="status_by_channel.parquet",
        )

        # ===========================================================
        # GOLD 4 — Cancellation Rate
        # ===========================================================
        gold_cancellation_rate_path = os.path.join(tmpdir, "cancellation_rate.parquet")
        print("gold_cancellation_rate_path", gold_cancellation_rate_path)

        con.execute(
            f"""
            COPY (
                WITH stats AS (
                    SELECT 
                        product,
                        SUM(quantity) AS total_units,
                        SUM(quantity) FILTER (WHERE status = 'cancelled') AS total_cancelled
                    FROM read_parquet('{silver_path}')
                    GROUP BY product
                )
                SELECT 
                    product,
                    total_units,
                    total_cancelled,
                    (total_cancelled * 100.0 / total_units) AS cancellation_rate
                FROM stats
                WHERE total_units >= 1  -- Filtro para evitar distorções com poucos dados
                ORDER BY cancellation_rate DESC
                LIMIT 5
            )
            TO '{gold_cancellation_rate_path}'
            (FORMAT PARQUET);
            """
        )

        s3.upload_file(
            Filename=gold_cancellation_rate_path,
            Bucket=gold_bucket,
            Key="cancellation_rate.parquet",
        )

        con.close()

    print("Gold layer successfully generated!")

