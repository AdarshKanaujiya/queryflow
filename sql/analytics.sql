-- 1. Monthly revenue trend
SELECT
    d.year,
    d.month_name,
    SUM(f.total_revenue) AS revenue,
    LAG(SUM(f.total_revenue)) OVER (ORDER BY d.year, d.month) AS prev_month,
    ROUND(
        (SUM(f.total_revenue) - LAG(SUM(f.total_revenue)) OVER (ORDER BY d.year, d.month))
        / NULLIF(LAG(SUM(f.total_revenue)) OVER (ORDER BY d.year, d.month), 0) * 100, 2
    ) AS growth_pct
FROM fact_orders f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 2. Top 10 customers by revenue
SELECT
    c.name,
    c.city,
    c.segment,
    SUM(f.total_revenue) AS lifetime_value,
    COUNT(DISTINCT f.order_id) AS total_orders,
    RANK() OVER (ORDER BY SUM(f.total_revenue) DESC) AS revenue_rank
FROM fact_orders f
JOIN dim_customers c ON f.customer_key = c.customer_key
GROUP BY c.name, c.city, c.segment
LIMIT 10;

-- 3. Product category performance
SELECT
    p.category,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.quantity) AS units_sold,
    SUM(f.total_revenue) AS revenue,
    SUM(f.profit) AS profit,
    ROUND(SUM(f.profit) / NULLIF(SUM(f.total_revenue), 0) * 100, 2) AS margin_pct
FROM fact_orders f
JOIN dim_products p ON f.product_key = p.product_key
GROUP BY p.category
ORDER BY profit DESC;

-- 4. Customer RFM scoring
WITH rfm AS (
    SELECT
        c.customer_id,
        c.name,
        MAX(d.full_date) AS last_order_date,
        COUNT(DISTINCT f.order_id) AS frequency,
        SUM(f.total_revenue) AS monetary,
        CURRENT_DATE - MAX(d.full_date) AS recency_days
    FROM fact_orders f
    JOIN dim_customers c ON f.customer_key = c.customer_key
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY c.customer_id, c.name
)
SELECT *,
    NTILE(5) OVER (ORDER BY recency_days ASC) AS r_score,
    NTILE(5) OVER (ORDER BY frequency DESC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary DESC) AS m_score
FROM rfm;

-- 5. Running total revenue
SELECT
    d.full_date,
    SUM(f.total_revenue) AS daily_revenue,
    SUM(SUM(f.total_revenue)) OVER (ORDER BY d.full_date) AS running_total
FROM fact_orders f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.full_date
ORDER BY d.full_date;

--Monthlty revenue
SELECT
    d.year,
    d.month_name,
    SUM(f.total_revenue) AS revenue,
    ROUND(SUM(f.profit), 2) AS profit
FROM fact_orders f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month
LIMIT 12;