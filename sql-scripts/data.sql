-- Create Database for Metabase
CREATE DATABASE metabase;

-- Connect to benchmark_db
\c benchmark_db;

-- Create Tables
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    full_name VARCHAR(200),
    country VARCHAR(50),
    city VARCHAR(100),
    registration_date DATE NOT NULL,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    user_segment VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    category VARCHAR(50) NOT NULL,
    subcategory VARCHAR(50),
    brand VARCHAR(100),
    price NUMERIC(10, 2) NOT NULL,
    cost NUMERIC(10, 2) NOT NULL,
    supplier_id INTEGER,
    stock_quantity INTEGER DEFAULT 0,
    weight_kg NUMERIC(6, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sales (
    sale_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(user_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    sale_date DATE NOT NULL,
    sale_timestamp TIMESTAMP NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    discount_percentage NUMERIC(5, 2) DEFAULT 0,
    tax_amount NUMERIC(10, 2) DEFAULT 0,
    total_amount NUMERIC(12, 2) NOT NULL,
    payment_method VARCHAR(50),
    shipping_cost NUMERIC(8, 2) DEFAULT 0,
    order_status VARCHAR(20) DEFAULT 'completed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Indexes for Performance
CREATE INDEX idx_users_country ON users(country);
CREATE INDEX idx_users_segment ON users(user_segment);
CREATE INDEX idx_users_registration ON users(registration_date);

CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_brand ON products(brand);
CREATE INDEX idx_products_price ON products(price);

CREATE INDEX idx_sales_user ON sales(user_id);
CREATE INDEX idx_sales_product ON sales(product_id);
CREATE INDEX idx_sales_date ON sales(sale_date);
CREATE INDEX idx_sales_timestamp ON sales(sale_timestamp);
CREATE INDEX idx_sales_status ON sales(order_status);

-- Composite Indexes for Analytics
CREATE INDEX idx_sales_date_user ON sales(sale_date, user_id);
CREATE INDEX idx_sales_date_product ON sales(sale_date, product_id);
CREATE INDEX idx_sales_user_product ON sales(user_id, product_id);

-- Create Materialized View for Common Analytics
CREATE MATERIALIZED VIEW sales_summary AS
SELECT 
    DATE_TRUNC('month', s.sale_date) as month,
    u.country,
    u.user_segment,
    p.category,
    p.brand,
    COUNT(*) as total_transactions,
    SUM(s.quantity) as total_quantity,
    SUM(s.total_amount) as total_revenue,
    AVG(s.total_amount) as avg_order_value,
    COUNT(DISTINCT s.user_id) as unique_customers
FROM sales s
JOIN users u ON s.user_id = u.user_id
JOIN products p ON s.product_id = p.product_id
GROUP BY 1, 2, 3, 4, 5;

CREATE INDEX idx_sales_summary_month ON sales_summary(month);