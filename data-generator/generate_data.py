import psycopg2
from faker import Faker
import random
from datetime import datetime, timedelta
from tqdm import tqdm
import numpy as np

# Configuration
DB_CONFIG = {
    'dbname': 'benchmark_db',
    'user': 'admin',
    'password': 'admin123',
    'host': 'localhost',
    'port': '5432'
}

BATCH_SIZE = 10000
NUM_USERS = 100000
NUM_PRODUCTS = 10000
NUM_SALES = 5000000

fake = Faker(['id_ID', 'en_US'])

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def generate_users(conn):
    """Generate user data"""
    print("🔄 Generating Users...")
    cursor = conn.cursor()
    
    countries = ['Indonesia', 'Singapore', 'Malaysia', 'Thailand', 'Philippines', 
                 'Vietnam', 'USA', 'UK', 'Australia', 'Japan']
    segments = ['VIP', 'Premium', 'Standard', 'Basic']
    
    users_data = []
    for i in tqdm(range(NUM_USERS)):
        country = random.choice(countries)
        users_data.append((
            fake.user_name(),
            fake.email(),
            fake.name(),
            country,
            fake.city(),
            fake.date_between(start_date='-3y', end_date='today'),
            fake.date_time_between(start_date='-30d', end_date='now'),
            random.choice([True, True, True, False]),  # 75% active
            np.random.choice(segments, p=[0.05, 0.15, 0.50, 0.30])
        ))
        
        if len(users_data) >= BATCH_SIZE:
            cursor.executemany(
                """INSERT INTO users (username, email, full_name, country, city, 
                   registration_date, last_login, is_active, user_segment)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                users_data
            )
            conn.commit()
            users_data = []
    
    if users_data:
        cursor.executemany(
            """INSERT INTO users (username, email, full_name, country, city, 
               registration_date, last_login, is_active, user_segment)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            users_data
        )
        conn.commit()
    
    cursor.close()
    print(f"✅ Generated {NUM_USERS} users")

def generate_products(conn):
    """Generate product data"""
    print("🔄 Generating Products...")
    cursor = conn.cursor()
    
    categories = {
        'Electronics': ['Smartphones', 'Laptops', 'Tablets', 'Accessories'],
        'Fashion': ['Clothing', 'Shoes', 'Bags', 'Watches'],
        'Home': ['Furniture', 'Kitchenware', 'Decor', 'Appliances'],
        'Sports': ['Equipment', 'Apparel', 'Supplements', 'Outdoor'],
        'Books': ['Fiction', 'Non-Fiction', 'Educational', 'Comics']
    }
    
    brands = ['Samsung', 'Apple', 'Nike', 'Adidas', 'Sony', 'LG', 'Xiaomi', 
              'Uniqlo', 'Zara', 'IKEA', 'Generic']
    
    products_data = []
    for i in tqdm(range(NUM_PRODUCTS)):
        category = random.choice(list(categories.keys()))
        subcategory = random.choice(categories[category])
        cost = round(random.uniform(10, 500), 2)
        price = round(cost * random.uniform(1.3, 2.5), 2)
        
        products_data.append((
            fake.catch_phrase(),
            category,
            subcategory,
            random.choice(brands),
            price,
            cost,
            random.randint(1, 100),
            random.randint(0, 1000),
            round(random.uniform(0.1, 25.0), 2)
        ))
        
        if len(products_data) >= BATCH_SIZE:
            cursor.executemany(
                """INSERT INTO products (product_name, category, subcategory, brand, 
                   price, cost, supplier_id, stock_quantity, weight_kg)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                products_data
            )
            conn.commit()
            products_data = []
    
    if products_data:
        cursor.executemany(
            """INSERT INTO products (product_name, category, subcategory, brand, 
               price, cost, supplier_id, stock_quantity, weight_kg)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            products_data
        )
        conn.commit()
    
    cursor.close()
    print(f"✅ Generated {NUM_PRODUCTS} products")

def generate_sales(conn):
    """Generate sales data"""
    print("🔄 Generating Sales...")
    cursor = conn.cursor()
    
    payment_methods = ['Credit Card', 'Debit Card', 'PayPal', 'Bank Transfer', 'Cash']
    statuses = ['completed', 'completed', 'completed', 'pending', 'cancelled']
    
    start_date = datetime.now() - timedelta(days=730)  # 2 years of data
    
    sales_data = []
    for i in tqdm(range(NUM_SALES)):
        sale_date = fake.date_time_between(start_date=start_date, end_date='now')
        user_id = random.randint(1, NUM_USERS)
        product_id = random.randint(1, NUM_PRODUCTS)
        quantity = random.randint(1, 10)
        unit_price = round(random.uniform(10, 1000), 2)
        discount = round(random.uniform(0, 20), 2) if random.random() < 0.3 else 0
        subtotal = unit_price * quantity * (1 - discount/100)
        tax = subtotal * 0.1
        shipping = round(random.uniform(5, 50), 2) if random.random() < 0.8 else 0
        total = round(subtotal + tax + shipping, 2)
        
        sales_data.append((
            user_id,
            product_id,
            sale_date.date(),
            sale_date,
            quantity,
            unit_price,
            discount,
            tax,
            total,
            random.choice(payment_methods),
            shipping,
            np.random.choice(statuses, p=[0.85, 0.10, 0.05])
        ))
        
        if len(sales_data) >= BATCH_SIZE:
            cursor.executemany(
                """INSERT INTO sales (user_id, product_id, sale_date, sale_timestamp, 
                   quantity, unit_price, discount_percentage, tax_amount, total_amount, 
                   payment_method, shipping_cost, order_status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                sales_data
            )
            conn.commit()
            sales_data = []
    
    if sales_data:
        cursor.executemany(
            """INSERT INTO sales (user_id, product_id, sale_date, sale_timestamp, 
               quantity, unit_price, discount_percentage, tax_amount, total_amount, 
               payment_method, shipping_cost, order_status)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            sales_data
        )
        conn.commit()
    
    cursor.close()
    print(f"✅ Generated {NUM_SALES} sales")

def refresh_materialized_views(conn):
    """Refresh materialized views"""
    print("🔄 Refreshing Materialized Views...")
    cursor = conn.cursor()
    cursor.execute("REFRESH MATERIALIZED VIEW sales_summary;")
    conn.commit()
    cursor.close()
    print("✅ Materialized views refreshed")

def main():
    print("🚀 Starting Data Generation...")
    print(f"Target: {NUM_USERS:,} users, {NUM_PRODUCTS:,} products, {NUM_SALES:,} sales")
    
    conn = get_connection()
    
    try:
        generate_users(conn)
        generate_products(conn)
        generate_sales(conn)
        refresh_materialized_views(conn)
        
        print("\n✅ Data generation completed successfully!")
        
        # Print statistics
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users;")
        print(f"Total Users: {cursor.fetchone()[0]:,}")
        
        cursor.execute("SELECT COUNT(*) FROM products;")
        print(f"Total Products: {cursor.fetchone()[0]:,}")
        
        cursor.execute("SELECT COUNT(*) FROM sales;")
        print(f"Total Sales: {cursor.fetchone()[0]:,}")
        
        cursor.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()