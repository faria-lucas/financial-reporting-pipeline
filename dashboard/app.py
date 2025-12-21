import sys
from pathlib import Path

# Add project root to PYTHONPATH
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR))

import streamlit as st
import duckdb
import tempfile
import os
import pandas as pd

from src.storage.s3_client import get_s3_client

# --------------------------------------------------
# Page config
# --------------------------------------------------
st.set_page_config(
    page_title="Financial Reporting Dashboard",
    layout="wide",
)

st.title("📊 Financial Reporting Dashboard")
st.caption("Gold layer analytics powered by DuckDB & MinIO")

# --------------------------------------------------
# S3 / MinIO
# --------------------------------------------------
s3 = get_s3_client()
BUCKET = "gold-sales"

# --------------------------------------------------
# Helper function
# --------------------------------------------------
@st.cache_data(show_spinner=True)
def load_parquet_from_s3(object_key: str) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmpdir:
        local_path = os.path.join(tmpdir, object_key)

        s3.download_file(
            Bucket=BUCKET,
            Key=object_key,
            Filename=local_path,
        )

        con = duckdb.connect()
        df = con.execute(
            f"SELECT * FROM read_parquet('{local_path}')"
        ).df()
        con.close()

    return df

# --------------------------------------------------
# Load data
# --------------------------------------------------
sales_by_channel = load_parquet_from_s3("sales_by_channel.parquet")
revenue_by_product = load_parquet_from_s3("revenue_by_product.parquet")

# --------------------------------------------------
# KPIs
# --------------------------------------------------
total_revenue = sales_by_channel["total_revenue"].sum()
total_units = sales_by_channel["total_units"].sum()
total_sales = sales_by_channel["total_sales"].sum()

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Revenue", f"{total_revenue:,.2f}")
col2.metric("📦 Units Sold", f"{int(total_units):,}")
col3.metric("🧾 Total Sales", f"{int(total_sales):,}")

st.divider()

# --------------------------------------------------
# Charts
# --------------------------------------------------
st.subheader("Revenue by Channel")
st.bar_chart(
    sales_by_channel.set_index("channel")["total_revenue"]
)

st.subheader("Revenue by Product")
st.bar_chart(
    revenue_by_product.set_index("product")["total_revenue"]
)

# --------------------------------------------------
# Tables
# --------------------------------------------------
with st.expander("View raw Gold datasets"):
    st.write("Sales by Channel")
    st.dataframe(sales_by_channel)

    st.write("Revenue by Product")
    st.dataframe(revenue_by_product)
