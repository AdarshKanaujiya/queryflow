-- Dimension Tables

CREATE TABLE dim_customers (
    customer_key SERIAL PRIMARY KEY,
    customer_id INT UNIQUE NOT NULL,
    name VARCHAR(100),
    email VARCHAR(100),
    city VARCHAR(100),
    segment VARCHAR(50),
    signup_date DATE
);

CREATE TABLE dim_products (
    product_key SERIAL PRIMARY KEY,
    product_id INT UNIQUE NOT NULL,
    name VARCHAR(200),
    category VARCHAR(100),
    cost_price NUMERIC(10,2),
    selling_price NUMERIC(10,2)
);

CREATE TABLE dim_date (
    date_key SERIAL PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    day INT,
    month INT,
    quarter INT,
    year INT,
    month_name VARCHAR(20),
    day_of_week VARCHAR(20)
);

-- Fact Table

CREATE TABLE fact_orders (
    order_key SERIAL PRIMARY KEY,
    order_id INT NOT NULL,
    customer_key INT REFERENCES dim_customers(customer_key),
    product_key INT REFERENCES dim_products(product_key),
    date_key INT REFERENCES dim_date(date_key),
    quantity INT,
    unit_price NUMERIC(10,2),
    total_revenue NUMERIC(10,2),
    cost NUMERIC(10,2),
    profit NUMERIC(10,2),
    status VARCHAR(50)
);

-- Raw staging table (loaded first before transformation)

CREATE TABLE stg_orders_raw (
    order_id INT,
    customer_id INT,
    order_date DATE,
    status VARCHAR(50),
    total_amount NUMERIC(10,2),
    loaded_at TIMESTAMP DEFAULT NOW()
);

-- Audit log table

CREATE TABLE etl_audit_log (
    log_id SERIAL PRIMARY KEY,
    pipeline_name VARCHAR(100),
    run_at TIMESTAMP DEFAULT NOW(),
    rows_processed INT,
    status VARCHAR(20),
    message TEXT
);