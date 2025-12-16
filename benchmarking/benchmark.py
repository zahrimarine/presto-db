import psycopg2
import prestodb
import trino
import time
import json
from datetime import datetime
import statistics

# Database Configurations
POSTGRES_CONFIG = {
    'dbname': 'benchmark_db',
    'user': 'admin',
    'password': 'admin123',
    'host': 'localhost',
    'port': '5432'
}

PRESTO_CONFIG = {
    'host': 'localhost',
    'port': 8080,
    'user': 'admin',
    'catalog': 'postgresql',
    'schema': 'public'
}

TRINO_CONFIG = {
    'host': 'localhost',
    'port': 8081,
    'user': 'admin',
    'catalog': 'postgresql',
    'schema': 'public'
}

QUERIES = {
    "Q1_monthly_revenue": """
        SELECT 
            DATE_TRUNC('month', s.sale_date) as month,
            u.country,
            p.category,
            SUM(s.total_amount) as total_revenue
        FROM sales s
        JOIN users u ON s.user_id = u.user_id
        JOIN products p ON s.product_id = p.product_id
        WHERE s.order_status = 'completed'
        GROUP BY 1, 2, 3
        ORDER BY 4 DESC
        LIMIT 1000;
    """,
    
    "Q2_top_products": """
        SELECT 
            p.product_name,
            p.category,
            SUM(s.quantity) as total_sold,
            SUM(s.total_amount) as revenue
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        WHERE s.order_status = 'completed'
        GROUP BY p.product_name, p.category
        ORDER BY revenue DESC
        LIMIT 100;
    """,
    
    "Q3_customer_segments": """
        SELECT 
            u.user_segment,
            u.country,
            COUNT(DISTINCT s.user_id) as customers,
            SUM(s.total_amount) as revenue,
            AVG(s.total_amount) as avg_order
        FROM sales s
        JOIN users u ON s.user_id = u.user_id
        WHERE s.order_status = 'completed'
        GROUP BY u.user_segment, u.country
        ORDER BY revenue DESC;
    """,
    
    "Q4_complex_aggregation": """
        SELECT 
            DATE_TRUNC('quarter', s.sale_date) as quarter,
            u.country,
            p.category,
            COUNT(DISTINCT s.user_id) as customers,
            COUNT(s.sale_id) as orders,
            SUM(s.total_amount) as revenue,
            AVG(s.total_amount) as avg_order
        FROM sales s
        JOIN users u ON s.user_id = u.user_id
        JOIN products p ON s.product_id = p.product_id
        WHERE s.order_status = 'completed'
        GROUP BY 1, 2, 3
        HAVING SUM(s.total_amount) > 1000
        ORDER BY quarter DESC, revenue DESC;
    """
}

def benchmark_postgresql(query_name, query, iterations=3):
    """Benchmark PostgreSQL direct query"""
    times = []
    
    for i in range(iterations):
        conn = psycopg2.connect(**POSTGRES_CONFIG)
        cursor = conn.cursor()
        
        start_time = time.time()
        cursor.execute(query)
        results = cursor.fetchall()
        end_time = time.time()
        
        execution_time = (end_time - start_time) * 1000  # Convert to ms
        times.append(execution_time)
        
        cursor.close()
        conn.close()
        
        print(f"  PostgreSQL - Iteration {i+1}: {execution_time:.2f}ms")
    
    return {
        'query': query_name,
        'engine': 'PostgreSQL',
        'avg_time_ms': statistics.mean(times),
        'min_time_ms': min(times),
        'max_time_ms': max(times),
        'std_dev': statistics.stdev(times) if len(times) > 1 else 0,
        'row_count': len(results)
    }

def benchmark_presto(query_name, query, iterations=3):
    """Benchmark PrestoDb"""
    times = []
    
    for i in range(iterations):
        conn = prestodb.dbapi.connect(**PRESTO_CONFIG)
        cursor = conn.cursor()
        
        start_time = time.time()
        cursor.execute(query)
        results = cursor.fetchall()
        end_time = time.time()
        
        execution_time = (end_time - start_time) * 1000
        times.append(execution_time)
        
        cursor.close()
        
        print(f"  PrestoDb - Iteration {i+1}: {execution_time:.2f}ms")
    
    return {
        'query': query_name,
        'engine': 'PrestoDb',
        'avg_time_ms': statistics.mean(times),
        'min_time_ms': min(times),
        'max_time_ms': max(times),
        'std_dev': statistics.stdev(times) if len(times) > 1 else 0,
        'row_count': len(results)
    }

def benchmark_trino(query_name, query, iterations=3):
    """Benchmark Trino"""
    times = []
    
    for i in range(iterations):
        conn = trino.dbapi.connect(**TRINO_CONFIG)
        cursor = conn.cursor()
        
        start_time = time.time()
        cursor.execute(query)
        results = cursor.fetchall()
        end_time = time.time()
        
        execution_time = (end_time - start_time) * 1000
        times.append(execution_time)
        
        cursor.close()
        
        print(f"  Trino - Iteration {i+1}: {execution_time:.2f}ms")
    
    return {
        'query': query_name,
        'engine': 'Trino',
        'avg_time_ms': statistics.mean(times),
        'min_time_ms': min(times),
        'max_time_ms': max(times),
        'std_dev': statistics.stdev(times) if len(times) > 1 else 0,
        'row_count': len(results)
    }

def run_benchmarks():
    """Run all benchmarks"""
    print("🚀 Starting Benchmark Tests...")
    print("=" * 80)
    
    results = []
    
    for query_name, query in QUERIES.items():
        print(f"\n📊 Running: {query_name}")
        print("-" * 80)
        
        # PostgreSQL
        try:
            pg_result = benchmark_postgresql(query_name, query)
            results.append(pg_result)
        except Exception as e:
            print(f"❌ PostgreSQL Error: {e}")
        
        # PrestoDb
        try:
            presto_result = benchmark_presto(query_name, query)
            results.append(presto_result)
        except Exception as e:
            print(f"❌ PrestoDb Error: {e}")
        
        # Trino
        try:
            trino_result = benchmark_trino(query_name, query)
            results.append(trino_result)
        except Exception as e:
            print(f"❌ Trino Error: {e}")
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"benchmark_results_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n✅ Results saved to: {filename}")
    
    # Print summary
    print("\n" + "=" * 80)
    print("📈 BENCHMARK SUMMARY")
    print("=" * 80)
    
    for query_name in QUERIES.keys():
        query_results = [r for r in results if r['query'] == query_name]
        print(f"\n{query_name}:")
        for r in query_results:
            print(f"  {r['engine']:12} - Avg: {r['avg_time_ms']:8.2f}ms | "
                  f"Min: {r['min_time_ms']:8.2f}ms | Max: {r['max_time_ms']:8.2f}ms")

if __name__ == "__main__":
    run_benchmarks()