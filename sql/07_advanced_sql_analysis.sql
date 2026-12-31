-- ============================================================================
-- STAGE 4: 07_advanced_sql_analysis.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Demonstrate advanced analytical SQL patterns — CTEs, subqueries,
--          JOINs, GROUP BY/HAVING, CASE WHEN, conditional aggregation, date
--          functions, and window functions (ROW_NUMBER, RANK, LAG).
-- ============================================================================

-- QUERY 7.1: top_products_per_market_row_number | Top 3 revenue products within each Market (CTE + ROW_NUMBER)
WITH market_product_sales AS (
    SELECT
        "Market" AS market,
        "Product Card Id" AS product_card_id,
        "Product Name" AS product_name,
        SUM("Order Item Quantity") AS total_quantity,
        ROUND(SUM("Sales"), 2) AS gross_sales,
        ROUND(SUM("Benefit per order"), 2) AS total_profit
    FROM supply_chain
    GROUP BY "Market", "Product Card Id", "Product Name"
),
ranked AS (
    SELECT
        market,
        product_card_id,
        product_name,
        total_quantity,
        gross_sales,
        total_profit,
        ROW_NUMBER() OVER (PARTITION BY market ORDER BY gross_sales DESC) AS rn
    FROM market_product_sales
)
SELECT
    market,
    rn AS sales_rank_in_market,
    product_card_id,
    product_name,
    total_quantity,
    gross_sales,
    total_profit
FROM ranked
WHERE rn <= 3
ORDER BY market, rn;

-- QUERY 7.2: region_risk_ranking | Rank all 23 regions by shipped late delivery % & compare to global avg (RANK + subquery + JOIN)
WITH region_stats AS (
    SELECT
        "Order Region" AS order_region,
        "Market" AS market,
        COUNT(*) AS order_items,
        SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END) AS shipped_items,
        SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) AS late_items,
        ROUND(SUM("Sales"), 2) AS gross_sales,
        ROUND(SUM("Benefit per order"), 2) AS total_profit
    FROM supply_chain
    GROUP BY "Order Region", "Market"
),
global_avg AS (
    SELECT
        100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
              / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END) AS global_late_pct_shipped
    FROM supply_chain
)
SELECT
    RANK() OVER (ORDER BY (100.0 * r.late_items / r.shipped_items) DESC) AS delay_rank,
    r.order_region,
    r.market,
    r.shipped_items,
    r.late_items,
    ROUND(100.0 * r.late_items / r.shipped_items, 2) AS late_pct_shipped,
    ROUND(g.global_late_pct_shipped, 2) AS global_avg_late_pct,
    ROUND((100.0 * r.late_items / r.shipped_items) - g.global_late_pct_shipped, 2) AS variance_vs_global_pp,
    r.gross_sales,
    r.total_profit,
    CASE
        WHEN (100.0 * r.late_items / r.shipped_items) >= g.global_late_pct_shipped + 1.0 THEN 'High Risk (>+1pp)'
        WHEN (100.0 * r.late_items / r.shipped_items) > g.global_late_pct_shipped THEN 'Above Average'
        ELSE 'Below Average'
    END AS sla_risk_tier
FROM region_stats r
CROSS JOIN global_avg g
ORDER BY delay_rank;

-- QUERY 7.3: mom_revenue_profit_lag | Month-over-month sales and profit momentum using LAG()
WITH monthly AS (
    SELECT
        strftime('%Y-%m', "order date (DateOrders)") AS year_month,
        COUNT(DISTINCT "Order Id") AS unique_orders,
        SUM("Sales") AS gross_sales,
        SUM("Benefit per order") AS total_profit
    FROM supply_chain
    GROUP BY year_month
)
SELECT
    year_month,
    unique_orders,
    ROUND(gross_sales, 2) AS gross_sales,
    ROUND(LAG(gross_sales) OVER (ORDER BY year_month), 2) AS prev_month_sales,
    ROUND(100.0 * (gross_sales - LAG(gross_sales) OVER (ORDER BY year_month))
          / NULLIF(LAG(gross_sales) OVER (ORDER BY year_month), 0), 2) AS mom_sales_pct,
    ROUND(total_profit, 2) AS total_profit,
    ROUND(100.0 * (total_profit - LAG(total_profit) OVER (ORDER BY year_month))
          / NULLIF(LAG(total_profit) OVER (ORDER BY year_month), 0), 2) AS mom_profit_pct
FROM monthly
ORDER BY year_month;

-- QUERY 7.4: cumulative_pareto_product_sales | Cumulative sales share showing Pareto concentration across 118 products
WITH prod_sales AS (
    SELECT
        "Product Card Id" AS product_card_id,
        "Product Name" AS product_name,
        "Category Name" AS category_name,
        SUM("Sales") AS gross_sales,
        SUM("Benefit per order") AS total_profit
    FROM supply_chain
    GROUP BY "Product Card Id", "Product Name", "Category Name"
),
pareto AS (
    SELECT
        ROW_NUMBER() OVER (ORDER BY gross_sales DESC) AS sales_rank,
        product_card_id,
        product_name,
        category_name,
        gross_sales,
        total_profit,
        SUM(gross_sales) OVER (ORDER BY gross_sales DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_sales,
        SUM(gross_sales) OVER () AS total_portfolio_sales
    FROM prod_sales
)
SELECT
    sales_rank,
    product_card_id,
    product_name,
    category_name,
    ROUND(gross_sales, 2) AS gross_sales,
    ROUND(total_profit, 2) AS total_profit,
    ROUND(100.0 * gross_sales / total_portfolio_sales, 2) AS product_sales_share_pct,
    ROUND(100.0 * running_sales / total_portfolio_sales, 2) AS cumulative_sales_share_pct
FROM pareto
WHERE sales_rank <= 15
ORDER BY sales_rank;

-- QUERY 7.5: repeat_customer_cohort_analysis | Segment customers by order frequency (GROUP BY + HAVING + CASE WHEN)
WITH customer_orders AS (
    SELECT
        "Customer Id" AS customer_id,
        "Customer Segment" AS customer_segment,
        COUNT(DISTINCT "Order Id") AS order_count,
        SUM("Sales") AS total_sales,
        SUM("Benefit per order") AS total_profit,
        MIN("order date (DateOrders)") AS first_order_date,
        MAX("order date (DateOrders)") AS last_order_date
    FROM supply_chain
    GROUP BY "Customer Id", "Customer Segment"
)
SELECT
    CASE
        WHEN order_count = 1 THEN '1. One-Time (1 order)'
        WHEN order_count BETWEEN 2 AND 3 THEN '2. Repeat (2–3 orders)'
        WHEN order_count BETWEEN 4 AND 6 THEN '3. Frequent (4–6 orders)'
        ELSE '4. High-Frequency (7+ orders)'
    END AS frequency_tier,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(DISTINCT "Customer Id") FROM supply_chain), 2) AS customer_share_pct,
    SUM(order_count) AS total_orders,
    ROUND(SUM(total_sales), 2) AS gross_sales,
    ROUND(SUM(total_profit), 2) AS total_profit,
    ROUND(AVG(total_sales), 2) AS avg_sales_per_customer,
    ROUND(AVG(julianday(last_order_date) - julianday(first_order_date)), 1) AS avg_lifespan_days
FROM customer_orders
GROUP BY frequency_tier
ORDER BY frequency_tier;

-- QUERY 7.6: high_value_loss_orders | High-value orders (> $1,000 gross) that still lost money (HAVING + JOIN)
WITH order_totals AS (
    SELECT
        "Order Id" AS order_id,
        "Customer Id" AS customer_id,
        "Market" AS market,
        "Order Region" AS order_region,
        "Order Status" AS order_status,
        "Shipping Mode" AS shipping_mode,
        COUNT(*) AS line_items,
        SUM("Sales") AS gross_sales,
        SUM("Order Item Discount") AS total_discount,
        SUM("Benefit per order") AS total_profit
    FROM supply_chain
    GROUP BY "Order Id", "Customer Id", "Market", "Order Region", "Order Status", "Shipping Mode"
    HAVING SUM("Sales") > 1000 AND SUM("Benefit per order") < 0
)
SELECT
    ot.order_id,
    ot.market,
    ot.order_region,
    ot.order_status,
    ot.shipping_mode,
    ot.line_items,
    ROUND(ot.gross_sales, 2) AS gross_sales,
    ROUND(ot.total_discount, 2) AS total_discount,
    ROUND(ot.total_profit, 2) AS total_profit
FROM order_totals ot
ORDER BY ot.total_profit ASC
LIMIT 15;
