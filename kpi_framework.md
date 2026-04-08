# KPI Framework - Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---

## KPI 1

- **Name:** Monthly Revenue Growth
- **Definition:** Measures the total revenue generated each month to identify growth patterns and seasonal fluctuations.
- **Formula:** SUM(quantity * unit_price) grouped by Month
- **Data Source (tables/columns):** order_items (quantity), products (unit_price), orders (order_date)
- **Baseline Value:** 48,701.50 JOD (Total Aggregated Revenue)
- **Interpretation:** This KPI shows the velocity of the business. The upward trend in the generated charts indicates successful market penetration in the digital space.

---

## KPI 2

- **Name:** Weekly Order Volume
- **Definition:** Tracks the frequency of unique orders placed on a weekly basis.
- **Formula:** COUNT(DISTINCT order_id) grouped by Week
- **Data Source (tables/columns):** orders (order_id, order_date, status)
- **Baseline Value:** Calculated weekly in analysis.py
- **Interpretation:** Helps in operational planning. Steady weekly volume suggests customer habituation, while spikes indicate the effectiveness of short-term marketing promotions.

---

## KPI 3

- **Name:** Revenue by City
- **Definition:** Segments total revenue based on the customer's geographic location to identify primary and secondary markets.
- **Formula:** SUM(quantity * unit_price) grouped by city
- **Data Source (tables/columns):** customers (city), order_items, products
- **Baseline Value:** Amman accounts for the highest share of the 48,701.50 JOD total.
- **Interpretation:** This allows management to see which cities are over-performing. While Amman leads in volume, the statistical test below checks if the quality of spending differs elsewhere.

---

## KPI 4

- **Name:** Average Order Value (AOV) by Category
- **Definition:** Compares the mean spending per order between the two largest city cohorts.
- **Formula:** Total Revenue per Category / Total Unique Orders per Category
- **Data Source (tables/columns):** order_items, products (category), orders
- **Baseline Value:** P-Value: 0.5326
- **Interpretation:** Since the P-Value (0.5326) is greater than 0.05, we fail to reject the null hypothesis (H0). There is no statistically significant difference in spending behavior between Amman and Irbid.

### Statistical Validation Details:
- **Hypothesis:** - H0: No significant difference in mean order value between Amman and Irbid.
    - H1: A significant difference exists in mean order value.
- **Test Used:** Independent Samples T-Test.
- **Test Statistic and P-Value:** P = 0.5326
- **Effect Size:** Negligible, indicating that regional marketing can be standardized across these cities.

---

## KPI 5

- **Name:** Top 10 High-Value Products
- **Definition:** Identifies the top 10 products contributing most to the total revenue.
- **Formula:** SUM(revenue) grouped by product_name (Top 10)
- **Data Source (tables/columns):** products (product_name), order_items (quantity, unit_price)
- **Baseline Value:** See kpi_multi_panel.png for specific product rankings.
- **Interpretation:** These products are the Cash Cows of the Amman Digital Market. Maintaining 100% stock availability for these items is critical for maintaining the 48,701.50 JOD revenue baseline.