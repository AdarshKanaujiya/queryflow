import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from transform import clean_customers, clean_products, clean_orders, clean_items, generate_date_dimension
from dotenv import load_dotenv
import os

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'queryflow'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'yourpassword')
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def load_dim_customers(conn, df):
    df = clean_customers(df)
    records = df[['customer_id','name','email','city','segment','signup_date']].values.tolist()
    cur = conn.cursor()
    execute_values(cur, """
        INSERT INTO dim_customers (customer_id, name, email, city, segment, signup_date)
        VALUES %s ON CONFLICT (customer_id) DO NOTHING
    """, records)
    conn.commit()
    print(f"Loaded {len(records)} customers")

def load_dim_products(conn, df):
    df = clean_products(df)
    records = df[['product_id','name','category','cost_price','selling_price']].values.tolist()
    cur = conn.cursor()
    execute_values(cur, """
        INSERT INTO dim_products (product_id, name, category, cost_price, selling_price)
        VALUES %s ON CONFLICT (product_id) DO NOTHING
    """, records)
    conn.commit()
    print(f"Loaded {len(records)} products")

def load_dim_date(conn):
    df = generate_date_dimension()
    records = df.values.tolist()
    cur = conn.cursor()
    execute_values(cur, """
        INSERT INTO dim_date (full_date, day, month, quarter, year, month_name, day_of_week)
        VALUES %s ON CONFLICT (full_date) DO NOTHING
    """, records)
    conn.commit()
    print("Loaded date dimension")

# FIX: Added 'products_df' argument
def load_fact_orders(conn, orders_df, items_df, products_df):
    orders_df = clean_orders(orders_df)
    
    # FIX: Pass the actual list of product IDs instead of []
    items_df = clean_items(items_df, orders_df['order_id'].tolist(), products_df['product_id'].tolist())

    cur = conn.cursor()

    cur.execute("SELECT customer_id, customer_key FROM dim_customers")
    customer_map = {row[0]: row[1] for row in cur.fetchall()}

    cur.execute("SELECT product_id, product_key FROM dim_products")
    product_map = {row[0]: row[1] for row in cur.fetchall()}

    cur.execute("SELECT full_date, date_key FROM dim_date")
    date_map = {str(row[0]): row[1] for row in cur.fetchall()}

    cur.execute("SELECT cost_price, product_key FROM dim_products")
    cost_map = {row[1]: row[0] for row in cur.fetchall()}

    records = []
    merged = items_df.merge(orders_df[['order_id','customer_id','order_date','status']], on='order_id')

    for _, row in merged.iterrows():
        ckey = customer_map.get(row['customer_id'])
        pkey = product_map.get(row['product_id'])
        dkey = date_map.get(str(row['order_date'].date()))
        
        if not ckey or not pkey or not dkey:
            continue
            
        cost = cost_map.get(pkey, 0)
        cost = float(cost)
        revenue = row['quantity'] * row['unit_price']
        profit = revenue - (row['quantity'] * cost)
        records.append((
            row['order_id'], ckey, pkey, dkey,
            row['quantity'], row['unit_price'],
            round(revenue, 2), round(row['quantity'] * cost, 2),
            round(profit, 2), row['status']
        ))

    execute_values(cur, """
        INSERT INTO fact_orders
        (order_id, customer_key, product_key, date_key, quantity, unit_price, total_revenue, cost, profit, status)
        VALUES %s
    """, records)
    conn.commit()
    print(f"Loaded {len(records)} fact records")

def log_audit(conn, pipeline, rows, status, message):
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO etl_audit_log (pipeline_name, rows_processed, status, message)
        VALUES (%s, %s, %s, %s)
    """, (pipeline, rows, status, message))
    conn.commit()

if __name__ == '__main__':
    conn = get_connection()
    try:
        if os.path.exists('../data'):
            data_prefix = '../data/'
        else:
            data_prefix = 'data/'

        customers = pd.read_csv(f'{data_prefix}customers.csv')
        products = pd.read_csv(f'{data_prefix}products.csv')
        orders = pd.read_csv(f'{data_prefix}orders.csv')
        items = pd.read_csv(f'{data_prefix}order_items.csv')

        load_dim_date(conn)
        load_dim_customers(conn, customers)
        load_dim_products(conn, products)
        
        # FIX: Passing 'products' to the function
        load_fact_orders(conn, orders, items, products)
        
        log_audit(conn, 'queryflow_etl', len(orders), 'SUCCESS', 'Pipeline completed')
        print("ETL completed successfully")
    except Exception as e:
        log_audit(conn, 'queryflow_etl', 0, 'FAILED', str(e))
        print(f"ETL failed: {e}")
    finally:
        conn.close()