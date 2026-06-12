import pandas as pd

def clean_customers(df):
    df = df.drop_duplicates(subset='customer_id')
    df = df.dropna(subset=['customer_id', 'email'])
    df['email'] = df['email'].str.lower().str.strip()
    df['name'] = df['name'].str.strip()
    df['signup_date'] = pd.to_datetime(df['signup_date'])
    return df

def clean_products(df):
    df = df.drop_duplicates(subset='product_id')
    df = df.dropna(subset=['product_id', 'selling_price'])
    df = df[df['selling_price'] > 0]
    df = df[df['cost_price'] > 0]
    return df

def clean_orders(df):
    df = df.drop_duplicates(subset='order_id')
    df = df.dropna(subset=['order_id', 'customer_id', 'order_date'])
    df['order_date'] = pd.to_datetime(df['order_date'])
    df = df[df['total_amount'] > 0]
    return df

def clean_items(df, valid_order_ids, valid_product_ids):
    df = df[df['order_id'].isin(valid_order_ids)]
    df = df[df['product_id'].isin(valid_product_ids)]
    df = df[df['quantity'] > 0]
    df = df[df['unit_price'] > 0]
    return df

def generate_date_dimension(start='2022-01-01', end='2026-12-31'):
    dates = pd.date_range(start=start, end=end)
    dim_date = pd.DataFrame({
        'full_date': dates,
        'day': dates.day,
        'month': dates.month,
        'quarter': dates.quarter,
        'year': dates.year,
        'month_name': dates.strftime('%B'),
        'day_of_week': dates.strftime('%A')
    })
    return dim_date