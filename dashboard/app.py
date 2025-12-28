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
import plotly.express as px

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
status_by_channel = load_parquet_from_s3("status_by_channel.parquet")
cancellation_rate = load_parquet_from_s3("cancellation_rate.parquet")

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
# Advanced Analytics 1
# --------------------------------------------------
df_clean = status_by_channel.fillna(0)

# Transforming columns into lines
df_melted = df_clean.melt(
    id_vars='channel', 
    value_vars=['total_completed', 'total_cancelled', 'total_pending'],
    var_name='Status', 
    value_name='Amount'
)

st.subheader("Status by Channel")

# Creating the plot using Plotly
fig = px.bar(
    df_melted, 
    x='channel', 
    y='Amount', 
    color='Status',
    title="Distribution of Status by Channel",
    labels={'Amount': 'Total Units', 'channel': 'Channel'},
    color_discrete_map={
        'total_completed': '#2ecc71', # Green
        'total_pending': '#f1c40f',   # Yellow
        'total_cancelled': '#e74c3c'  # Red
    },
    barmode='stack' # Stacked
)

# 4. Display in Streamlit
st.plotly_chart(fig, width="stretch")

# --------------------------------------------------
# Advanced Analytics 2
# --------------------------------------------------
df_cancellation_rate_clean = cancellation_rate.fillna(0)

df_plot = df_cancellation_rate_clean.sort_values(by='cancellation_rate', ascending=True)

st.subheader("Alert: Cancellation Rate by Product")

fig = px.bar(
    df_plot,
    x='cancellation_rate',
    y='product',
    orientation='h',
    title="Top 5 Products with the Highest Cancellation Rate",
    labels={'cancellation_rate': 'Cancellation Rate (%)', 'product': 'Product'},
    text_auto='.1f', # Shows the percentage inside/next to the bar
    color='cancellation_rate', # The color changes according to the value
    color_continuous_scale='Reds' # Color scale from white to red
)

# Fine-tuning for the layout
fig.update_layout(
    xaxis_range=[0, 100], # Ensures the scale goes up to 100%
    showlegend=False,
    height=400
)

st.plotly_chart(fig, width="stretch")

# --------------------------------------------------
# Tables
# --------------------------------------------------
with st.expander("View raw Gold datasets"):
    st.write("Sales by Channel")
    st.dataframe(sales_by_channel)

    st.write("Revenue by Product")
    st.dataframe(revenue_by_product)
