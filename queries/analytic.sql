-- Query 1: Monthly Revenue by Country and Category
SELECT 
    DATE_TRUNC('month', s.sale_date) as month,
    u.country,
    p.category,
    COUNT(DISTINCT s.sale_id) as total_orders,
    COUNT(DISTINCT s.user_id) as unique_customers,
    SUM(s.quantity) as total_items_sold,
    SUM(s.total_amount) as total_revenue,
    AVG(s.total_amount) as avg_order_value,
    SUM(s.total_amount - (p.cost * s.quantity)) as total_profit
FROM sales s
JOIN users u ON s.user_id = u.user_id
JOIN products p ON s.product_id = p.product_id
WHERE s.order_status = 'completed'
    AND s.sale_date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY 1, 2, 3
ORDER BY 1 DESC, 8 DESC;

-- Query 2: Top 100 Products by Revenue with Customer Segments
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    COUNT(DISTINCT s.user_id) as unique_buyers,
    SUM(s.quantity) as total_quantity_sold,
    SUM(s.total_amount) as total_revenue,
    AVG(s.total_amount) as avg_transaction_value,
    COUNT(CASE WHEN u.user_segment = 'VIP' THEN 1 END) as vip_purchases,
    COUNT(CASE WHEN u.user_segment = 'Premium' THEN 1 END) as premium_purchases,
    SUM(s.total_amount - (p.cost * s.quantity)) as total_profit_margin,
    (SUM(s.total_amount - (p.cost * s.quantity)) / SUM(s.total_amount)) * 100 as profit_margin_pct
FROM sales s
JOIN products p ON s.product_id = p.product_id
JOIN users u ON s.user_id = u.user_id
WHERE s.sale_date >= CURRENT_DATE - INTERVAL '6 months'
    AND s.order_status = 'completed'
GROUP BY p.product_id, p.product_name, p.category, p.brand
ORDER BY total_revenue DESC
LIMIT 100;

-- Query 3: Customer Cohort Analysis
WITH first_purchase AS (
    SELECT 
        user_id,
        DATE_TRUNC('month', MIN(sale_date)) as cohort_month
    FROM sales
    WHERE order_status = 'completed'
    GROUP BY user_id
),
cohort_data AS (
    SELECT 
        fp.cohort_month,
        DATE_TRUNC('month', s.sale_date) as transaction_month,
        COUNT(DISTINCT s.user_id) as active_users,
        SUM(s.total_amount) as revenue
    FROM sales s
    JOIN first_purchase fp ON s.user_id = fp.user_id
    WHERE s.order_status = 'completed'
    GROUP BY fp.cohort_month, DATE_TRUNC('month', s.sale_date)
)
SELECT 
    cohort_month,
    transaction_month,
    active_users,
    revenue,
    EXTRACT(MONTH FROM AGE(transaction_month, cohort_month)) as months_since_first_purchase,
    revenue / NULLIF(active_users, 0) as avg_revenue_per_user
FROM cohort_data
WHERE cohort_month >= CURRENT_DATE - INTERVAL '24 months'
ORDER BY cohort_month, transaction_month;

-- Query 4: Category Performance with Growth Metrics
WITH monthly_sales AS (
    SELECT 
        DATE_TRUNC('month', s.sale_date) as month,
        p.category,
        SUM(s.total_amount) as revenue,
        COUNT(DISTINCT s.user_id) as customers,
        COUNT(s.sale_id) as orders
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    WHERE s.order_status = 'completed'
        AND s.sale_date >= CURRENT_DATE - INTERVAL '12 months'
    GROUP BY 1, 2
)
SELECT 
    month,
    category,
    revenue,
    customers,
    orders,
    LAG(revenue) OVER (PARTITION BY category ORDER BY month) as prev_month_revenue,
    ((revenue - LAG(revenue) OVER (PARTITION BY category ORDER BY month)) / 
     NULLIF(LAG(revenue) OVER (PARTITION BY category ORDER BY month), 0) * 100) as revenue_growth_pct,
    revenue / NULLIF(customers, 0) as revenue_per_customer
FROM monthly_sales
ORDER BY month DESC, revenue DESC;

-- Query 5: Complex Multi-Dimension Analysis
SELECT 
    u.country,
    u.user_segment,
    p.category,
    p.brand,
    DATE_TRUNC('quarter', s.sale_date) as quarter,
    COUNT(DISTINCT s.user_id) as unique_customers,
    COUNT(s.sale_id) as total_transactions,
    SUM(s.quantity) as total_items,
    SUM(s.total_amount) as total_revenue,
    AVG(s.total_amount) as avg_order_value,
    SUM(CASE WHEN s.discount_percentage > 0 THEN 1 ELSE 0 END) as discounted_orders,
    AVG(CASE WHEN s.discount_percentage > 0 THEN s.discount_percentage ELSE 0 END) as avg_discount_pct,
    SUM(s.shipping_cost) as total_shipping_cost,
    SUM(s.total_amount - (p.cost * s.quantity) - s.shipping_cost) as net_profit
FROM sales s
JOIN users u ON s.user_id = u.user_id
JOIN products p ON s.product_id = p.product_id
WHERE s.order_status = 'completed'
    AND s.sale_date >= CURRENT_DATE - INTERVAL '24 months'
    AND u.is_active = true
GROUP BY u.country, u.user_segment, p.category, p.brand, DATE_TRUNC('quarter', s.sale_date)
HAVING SUM(s.total_amount) > 1000
ORDER BY quarter DESC, total_revenue DESC;

-- Query 6: RFM Analysis (Recency, Frequency, Monetary)
WITH rfm_data AS (
    SELECT 
        s.user_id,
        u.full_name,
        u.country,
        u.user_segment,
        MAX(s.sale_date) as last_purchase_date,
        CURRENT_DATE - MAX(s.sale_date) as days_since_last_purchase,
        COUNT(s.sale_id) as purchase_frequency,
        SUM(s.total_amount) as total_monetary_value,
        AVG(s.total_amount) as avg_order_value
    FROM sales s
    JOIN users u ON s.user_id = u.user_id
    WHERE s.order_status = 'completed'
    GROUP BY s.user_id, u.full_name, u.country, u.user_segment
)
SELECT 
    user_id,
    full_name,
    country,
    user_segment,
    last_purchase_date,
    days_since_last_purchase,
    purchase_frequency,
    total_monetary_value,
    avg_order_value,
    NTILE(5) OVER (ORDER BY days_since_last_purchase) as recency_score,
    NTILE(5) OVER (ORDER BY purchase_frequency DESC) as frequency_score,
    NTILE(5) OVER (ORDER BY total_monetary_value DESC) as monetary_score
FROM rfm_data
WHERE days_since_last_purchase <= 365
ORDER BY total_monetary_value DESC
LIMIT 1000;