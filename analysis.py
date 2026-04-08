"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine


def connect_db():
    """Create a SQLAlchemy engine connected to the amman_market database.

    Returns:
        engine: SQLAlchemy engine instance

    Notes:
        Use DATABASE_URL environment variable if set, otherwise default to:
        postgresql://postgres:postgres@localhost:5432/amman_market
    """
    # TODO: Create and return a SQLAlchemy engine using DATABASE_URL or a default
    db_url = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/amman_market")
    return create_engine(db_url)


def extract_data(engine):
    """Extract all required tables from the database into DataFrames.

    Args:
        engine: SQLAlchemy engine connected to amman_market

    Returns:
        dict: mapping of table names to DataFrames
              (e.g., {"customers": df, "products": df, "orders": df, "order_items": df})
    """
    # TODO: Query each table and return a dictionary of DataFrames
    customers = pd.read_sql("SELECT * FROM customers", engine)
    products = pd.read_sql("SELECT * FROM products", engine)
    
    orders = pd.read_sql("SELECT * FROM orders WHERE status != 'cancelled'", engine)
    order_items = pd.read_sql("SELECT * FROM order_items WHERE quantity <= 100", engine)
    
    return {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items
    }


def compute_kpis(data_dict):
    """Compute the 5 KPIs defined in kpi_framework.md.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of KPI names to their computed values (or DataFrames
              for time-series / cohort KPIs)

    Notes:
        At least 2 KPIs should be time-based and 1 should be cohort-based.
    """
    # TODO: Join tables as needed, then compute each KPI from your framework
    # TODO: Return results as a dictionary for use in visualizations
    orders = data_dict["orders"]
    items = data_dict["order_items"]
    products = data_dict["products"]
    customers = data_dict["customers"]

    # دمج الجداول للتحليل
    df = items.merge(orders, on='order_id').merge(products, on='product_id').merge(customers, on='customer_id')
    df['revenue'] = df['quantity'] * df['unit_price']
    df['order_date'] = pd.to_datetime(df['order_date'])

    # KPI 1: Monthly Revenue (Time-based)
    monthly_rev = df.resample('ME', on='order_date')['revenue'].sum()

    # KPI 2: Weekly Order Volume (Time-based)
    weekly_orders = df.resample('W', on='order_date')['order_id'].nunique()

    # KPI 3: Revenue by City (Cohort-based)
    city_rev = df.groupby('city')['revenue'].sum()

    # KPI 4: Average Order Value (AOV) by Category
    aov_category = df.groupby(['category', 'order_id'])['revenue'].sum().groupby('category').mean()

    # KPI 5: Total Sales per Product
    product_sales = df.groupby('product_name')['revenue'].sum().sort_values(ascending=False).head(10)

    return {
        "monthly_revenue": monthly_rev,
        "weekly_orders": weekly_orders,
        "city_revenue": city_rev,
        "aov_category": aov_category,
        "product_sales": product_sales,
        "raw_df": df
    }


def run_statistical_tests(data_dict):
    """Run hypothesis tests to validate patterns in the data.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of test names to results (test statistic, p-value,
              interpretation)

    Notes:
        Run at least one test. Consider:
        - Does average order value differ across product categories?
        - Is there a significant trend in monthly revenue?
        - Do customer cities differ in purchasing behavior?
    """
    # TODO: Select and run appropriate statistical tests
    # TODO: Interpret results (reject or fail to reject the null hypothesis)
    orders = data_dict["orders"]
    items = data_dict["order_items"]
    products = data_dict["products"]
    customers = data_dict["customers"]

    df = items.merge(orders, on='order_id')\
              .merge(products, on='product_id')\
              .merge(customers, on='customer_id')
    
    df['revenue'] = df['quantity'] * df['unit_price']

    amman_revenue = df[df['city'] == 'Amman'].groupby('order_id')['revenue'].sum()
    irbid_revenue = df[df['city'] == 'Irbid'].groupby('order_id')['revenue'].sum()

    t_stat, p_val = stats.ttest_ind(amman_revenue, irbid_revenue, nan_policy='omit')

    result = {
        "test_name": "Independent T-Test (Amman vs Irbid Revenue)",
        "statistic": t_stat,
        "p_value": p_val,
        "interpretation": "Reject H0" if p_val < 0.05 else "Fail to reject H0"
    }

    return {"city_comparison": result}


def create_visualizations(kpi_results, stat_results):
    """Create publication-quality charts for all 5 KPIs.

    Args:
        kpi_results: dict from compute_kpis()
        stat_results: dict from run_statistical_tests()

    Returns:
        None

    Side effects:
        Saves at least 5 PNG files to the output/ directory.
        Each chart should have a descriptive title stating the finding,
        proper axis labels, and annotations where appropriate.
    """
    # TODO: Create one visualization per KPI, saved to output/
    # TODO: Use appropriate chart types (bar, line, scatter, heatmap, etc.)
    # TODO: Ensure titles state the insight, not just the data
    sns.set_palette("colorblind")
    
    # 1. Monthly Revenue Line Chart
    plt.figure(figsize=(10, 6))
    kpi_results["monthly_revenue"].plot(kind='line', marker='o')
    plt.title("Revenue Showed Steady Growth Over Recent Months")
    plt.ylabel("Revenue (JOD)")
    plt.savefig("output/kpi_1_monthly_revenue.png")
    
    # 2. City Revenue Bar Chart
    plt.figure(figsize=(10, 6))
    kpi_results["city_revenue"].plot(kind='bar')
    plt.title("Amman Remains the Primary Revenue Contributor")
    plt.savefig("output/kpi_2_city_revenue.png")

    # 3. Multi-panel figure (Task requirement)
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    sns.boxplot(data=kpi_results["raw_df"], x='category', y='revenue', ax=axes[0])
    axes[0].set_title("Revenue Distribution by Category")
    
    kpi_results["product_sales"].plot(kind='barh', ax=axes[1])
    axes[1].set_title("Top 10 Products by Revenue")
    plt.tight_layout()
    plt.savefig("output/kpi_multi_panel.png")


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    # TODO: Connect to the database
    # TODO: Extract data
    # TODO: Compute KPIs
    # TODO: Run statistical tests
    # TODO: Create visualizations
    # TODO: Print a summary of KPI values and test results
    
    engine = connect_db()
    
    print("Extracting data...")
    data = extract_data(engine)
    
    print("Computing KPIs...")
    kpis = compute_kpis(data)
    
    print("Running statistical tests...")
    stats_res = run_statistical_tests(data)
    
    print("Generating charts...")
    create_visualizations(kpis, stats_res)
    
    print("\n--- Analysis Summary ---")
    print(f"Total Revenue: {kpis['raw_df']['revenue'].sum():.2f} JOD")
    print(f"Statistical Test (Amman vs Irbid) P-Value: {stats_res['city_comparison']['p_value']:.4f}")
    print("All charts saved in 'output/' folder.")


if __name__ == "__main__":
    main()
