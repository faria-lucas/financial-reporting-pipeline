# Financial Reporting Data Pipeline

End-to-end data engineering project that simulates a real-world reporting pipeline using a Medallion Architecture (Bronze, Silver, Gold).

The pipeline ingests data from multiple heterogeneous sources, validates and transforms it, and produces analytical datasets ready for reporting and dashboards.

---

## Business Scenario

A retail company receives sales data from three different channels:

- Legacy system → XML
- E-commerce platform → JSON
- Physical stores → Excel (XLSX)

Management requires:
- Consolidated analytical datasets
- A reliable and reproducible data pipeline
- Cloud-style storage decoupled from compute

---

## Architecture

**Medallion Architecture (simplified):**

- **Bronze**: Raw data ingestion (unchanged)
- **Silver**: Clean, validated, structured data
- **Gold**: Business-ready aggregations

**Storage and Processing:**
- Object Storage: MinIO (S3-compatible)
- Processing Engine: DuckDB
- Language: Python
- Data Quality: Pandera
- Format: Parquet

```mermaid
flowchart LR
    UI[Streamlit Dashboard] --> G[Gold Layer]
    CLI[Pipeline Entry CLI] --> B[Bronze Layer]
    B --> S[Silver Layer]
    S --> G
    G --> ST[(MinIO / S3)]
```

---

## Data Flow

1. Raw files are uploaded to the Bronze layer
2. Data is extracted, normalized and validated
3. Clean data is stored in the Silver layer (Parquet)
4. Analytical aggregations are generated in the Gold layer

---

## Project Structure

```text
financial-reporting-pipeline/
├── data/
│   └── landing/              # Sample input files
├── dashboard/                # Streamlit
├── src/
│   ├── extractors/           # JSON, XML, XLSX readers
│   ├── loaders/              # Bronze and Silver persistence
│   ├── aggregations/         # Gold layer logic
│   ├── validators/           # Pandera schemas
│   ├── storage/              # S3/MinIO client
│   ├── models/
│   ├── utils/  
│   └── main.py               # Pipeline entrypoint
├── README.md
└── docker-compose.yml
```
## How to Run
**Start infrastructure (MinIO)**

```bash
docker compose up -d
```
**Run Silver layer**

```bash
python -m src.main --stage silver
```
**Run Gold layer**

```bash
python -m src.main --stage gold
```

**Gold Datasets**

The pipeline produces the following analytical datasets:
- sales_by_channel
  - Total sales
  - Total units sold
  - Total revenue per channel

- revenue_by_product
  - Total units sold
  - Total revenue per product

All datasets are stored as Parquet files in object storage.

## Streamlit Dashboard

The project includes an interactive dashboard built with **Streamlit**, consuming data directly from the **Gold layer stored in object storage (MinIO)**.

The dashboard is intentionally decoupled from the data pipeline, reading only processed datasets and ensuring a clean separation between data processing and data presentation.

**Features**
- High-level KPIs (total revenue, total units sold, total sales)
- Revenue by channel visualization
- Revenue by product visualization
- Direct consumption of Gold Parquet datasets
- No dependency on local filesystem data

**How to run the dashboard**

Make sure the infrastructure is running and the Gold layer has been generated.

Start infrastructure
```bash
docker compose up -d
```

Run Silver and Gold stages (if not already executed)
```bash
python -m src.main --stage silver
python -m src.main --stage gold
```

Start the dashboard
```bash
streamlit run dashboard/app.py
```







