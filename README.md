# QueryFlow: Automated Sales Data Pipeline & Analytics Warehouse

QueryFlow is an end-to-end Data Engineering pipeline that generates, cleans, transforms, loads, and analyzes large-scale transactional sales data. The project demonstrates core data warehousing principles — raw data flows through a Python/Pandas ETL engine and gets modeled into a Star Schema in PostgreSQL, enabling advanced SQL analytics.

---

## Pipeline Architecture

```
Faker Data Generator
        ↓
Raw CSV Data (customers, products, orders, order_items)
        ↓
Python ETL Engine (Extract → Clean → Transform → Load)
        ↓
PostgreSQL Data Warehouse (Star Schema)
        ↓
SQL Analytics (Window Functions, CTEs, RFM Scoring)
        ↓
Matplotlib Visualizations
```

---

## Database Schema — Star Schema

```
dim_customers ──┐
                │
dim_products  ──┼──► fact_orders
                │
dim_date      ──┘

Supporting: etl_audit_log, stg_orders_raw
```

### Fact Table
fact_orders — order_id, customer_key, product_key, date_key, quantity, unit_price, total_revenue, cost, profit, status

### Dimension Tables
dim_customers — customer demographics and segments

dim_products — product details, categories, cost and selling prices

dim_date — pre-computed date attributes for fast time-series queries

### Operational Tables
etl_audit_log — tracks pipeline runs, row counts, status, and error messages

stg_orders_raw — staging table for raw ingestion before transformation

---

## ETL Engine

### 1. Data Generation
Generates 100K+ realistic transactional records using Python Faker library — customer profiles, product catalog across 5 categories, multi-line orders with quantities and prices.

### 2. Extract
Reads raw CSV files from the data/ folder into Pandas DataFrames.

### 3. Clean & Validate
- Removes duplicate records by ID
- Trims whitespace, lowercases emails, casts date fields
- Filters out records with invalid prices or zero quantities
- Programmatically generates date dimension from 2022 to 2026

### 4. Transform
- Maps raw IDs to surrogate keys (customer_key, product_key, date_key)
- Calculates line-level cost, total revenue, and net profit per order item
- Merges orders and items into fact records ready for loading

### 5. Load
- Batch inserts using psycopg2 execute_values for performance
- ON CONFLICT DO NOTHING for idempotent reloads
- Logs run stats to etl_audit_log on success or failure

---

## Analytics & Visualizations

### Monthly Revenue and Profit
Aggregates monthly sales and profit to highlight business growth trends.

![Monthly Revenue and Profit](images/monthly-revenue.png)

### Month-over-Month Revenue Growth
Computes MoM growth rates using LAG window function.

![Monthly Revenue Trend](images/Monthly-revenue-trend.png)

### Product Category Performance
Identifies top categories by units sold, revenue, and profit margin percentage.

![Product Category Performance](images/product-category-performance.png)

### Running Total Revenue
Tracks cumulative sales across all days using unbounded window function.

![Running Total Revenue](images/running-total-revenue.png)

### Top 10 Customers by Revenue
Ranks customers by Lifetime Value using RANK window function.

![Top 10 Customers](images/top-10-customer-by-revneue.png)

### Customer RFM Scoring
Scores customers on Recency, Frequency, and Monetary value using NTILE(5) window functions to classify customer segments.

![Customer RFM Scoring](images/customer-rfm-scoring.png)

---

## Setup & Installation

### Prerequisites
- Python 3.11+
- PostgreSQL (local instance)

### Steps

1. Clone the repository:
```
git clone <your-repo-url>
cd "Automated Sales Data Pipeline"
```

2. Install dependencies:
```
pip install -r requirements.txt
```

3. Create a .env file in root:
```
DB_HOST=localhost
DB_NAME=queryflow
DB_USER=postgres
DB_PASSWORD=yourpassword
```

4. Initialize database schema:
```
psql -U postgres -d queryflow -f sql/schema.sql
```

5. Generate data and run pipeline:
```
python etl/generate_data.py
python etl/load.py
```

---

## Tech Stack

Python, Pandas, PostgreSQL, psycopg2, Faker, Matplotlib, dotenv

---

## Key Highlights

- Star Schema design with fact and dimension tables optimized for analytical queries
- ETL engine handling deduplication, validation, surrogate key mapping, and profit calculation across 100K+ records
- Advanced SQL analytics using CTEs, Window Functions (LAG, RANK, NTILE), and RFM scoring
- Audit logging for pipeline monitoring and error tracking
- Batch inserts with idempotent ON CONFLICT handling for reliable reloads