# pyrefly: ignore [missing-import]
from faker import Faker
import pandas as pd
import random
import os

fake = Faker()

def generate_customers(n=500):
    customers = []
    for i in range(1, n+1):
        customers.append({
            'customer_id': i,
            'name': fake.name(),
            'email': fake.email(),
            'city': fake.city(),
            'segment': random.choice(['Retail', 'Wholesale', 'Online']),
            'signup_date': fake.date_between(start_date='-3y', end_date='-1y')
        })
    return pd.DataFrame(customers)

def generate_products(n=100):
    categories = ['Electronics', 'Clothing', 'Food', 'Sports', 'Books']
    products = []
    for i in range(1, n+1):
        cost = round(random.uniform(50, 5000), 2)
        products.append({
            'product_id': i,
            'name': fake.word().capitalize() + ' ' + fake.word().capitalize(),
            'category': random.choice(categories),
            'cost_price': cost,
            'selling_price': round(cost * random.uniform(1.2, 2.0), 2)
        })
    return pd.DataFrame(products)

def generate_orders(customers_df, products_df, n=100000):
    orders = []
    items = []
    statuses = ['Delivered', 'Shipped', 'Pending', 'Cancelled']
    order_id = 1
    item_id = 1

    for _ in range(n):
        customer = customers_df.sample(1).iloc[0]
        order_date = fake.date_between(start_date='-2y', end_date='today')
        num_items = random.randint(1, 5)
        total = 0
        order_products = products_df.sample(num_items)

        for _, product in order_products.iterrows():
            qty = random.randint(1, 10)
            price = product['selling_price']
            total += qty * price
            items.append({
                'item_id': item_id,
                'order_id': order_id,
                'product_id': product['product_id'],
                'quantity': qty,
                'unit_price': price
            })
            item_id += 1

        orders.append({
            'order_id': order_id,
            'customer_id': customer['customer_id'],
            'order_date': order_date,
            'status': random.choice(statuses),
            'total_amount': round(total, 2)
        })
        order_id += 1

    return pd.DataFrame(orders), pd.DataFrame(items)

if __name__ == '__main__':
    # Ensure the data directory exists relative to the script execution
    # If running from root, 'data' exists. If running from etl/, we need '../data'
    if os.path.exists('data'):
        data_dir = 'data'
    else:
        data_dir = '../data'
        
    os.makedirs(data_dir, exist_ok=True)
    
    customers = generate_customers()
    products = generate_products()
    orders, items = generate_orders(customers, products)

    customers.to_csv(f'{data_dir}/customers.csv', index=False)
    products.to_csv(f'{data_dir}/products.csv', index=False)
    orders.to_csv(f'{data_dir}/orders.csv', index=False)
    items.to_csv(f'{data_dir}/order_items.csv', index=False)
    print("Data generated successfully")