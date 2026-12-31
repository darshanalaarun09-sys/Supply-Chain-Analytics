-- ============================================================================
-- STAGE 4: 06_time_series_analysis.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Analyze monthly, yearly, and YoY revenue, profit, unique order
--          volume, and delivery reliability while explicitly flagging the
--          partial year 2018 (January only).
-- ============================================================================

-- QUERY 6.1: monthly_sales_profit_orders | Full 37-month time series (Jan 2015 – Jan 2018)
SELECT
    strftime('%Y-%m', "order date (DateOrders)")                                               AS year_month,
    CAST(strftime('%Y', "order date (DateOrders)") AS INTEGER)                                 AS order_year,
    CAST(strftime('%m', "order date (DateOrders)") AS INTEGER)                                 AS order_month,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    ROUND(SUM("Sales") / COUNT(DISTINCT "Order Id"), 2)                                        AS avg_order_value_gross,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped,
    CASE WHEN strftime('%Y-%m', "order date (DateOrders)") = '2018-01' THEN 'Partial Year (Jan only)'
         WHEN strftime('%Y-%m', "order date (DateOrders)") >= '2017-10' THEN 'Catalog Shift Period'
         ELSE 'Baseline Period'
    END                                                                                        AS period_flag
FROM supply_chain
GROUP BY year_month
ORDER BY year_month;

-- QUERY 6.2: yearly_summary_with_partial_flag | Annual totals explicitly flagging partial year 2018
SELECT
    strftime('%Y', "order date (DateOrders)")                                                  AS order_year,
    COUNT(DISTINCT strftime('%m', "order date (DateOrders)"))                                  AS months_present,
    CASE WHEN COUNT(DISTINCT strftime('%m', "order date (DateOrders)")) = 12
         THEN 'Complete Year' ELSE 'Partial Year (Jan only)' END                               AS completeness_flag,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    COUNT(DISTINCT "Category Name")                                                            AS distinct_categories,
    COUNT(DISTINCT "Department Name")                                                          AS distinct_departments,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    ROUND(SUM("Sales") / COUNT(DISTINCT "Order Id"), 2)                                        AS avg_order_value_gross,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped
FROM supply_chain
GROUP BY order_year
ORDER BY order_year;

-- QUERY 6.3: yoy_complete_years_comparison | YoY growth strictly across complete 12-month years (2015–2017)
WITH yearly AS (
    SELECT
        strftime('%Y', "order date (DateOrders)") AS order_year,
        COUNT(DISTINCT "Order Id") AS unique_orders,
        SUM("Sales") AS gross_sales,
        SUM("Order Item Total") AS net_sales,
        SUM("Benefit per order") AS total_profit
    FROM supply_chain
    GROUP BY order_year
    HAVING COUNT(DISTINCT strftime('%m', "order date (DateOrders)")) = 12
)
SELECT
    order_year,
    unique_orders,
    ROUND(gross_sales, 2) AS gross_sales,
    ROUND(LAG(gross_sales) OVER (ORDER BY order_year), 2) AS prev_year_gross_sales,
    ROUND(100.0 * (gross_sales - LAG(gross_sales) OVER (ORDER BY order_year))
          / LAG(gross_sales) OVER (ORDER BY order_year), 2) AS yoy_gross_sales_pct,
    ROUND(total_profit, 2) AS total_profit,
    ROUND(100.0 * (total_profit - LAG(total_profit) OVER (ORDER BY order_year))
          / LAG(total_profit) OVER (ORDER BY order_year), 2) AS yoy_profit_pct,
    ROUND(100.0 * (unique_orders - LAG(unique_orders) OVER (ORDER BY order_year))
          / LAG(unique_orders) OVER (ORDER BY order_year), 2) AS yoy_orders_pct
FROM yearly
ORDER BY order_year;

-- QUERY 6.4: january_yoy_apples_to_apples | Fair apples-to-apples comparison of January across 2015–2018
SELECT
    strftime('%Y-%m', "order date (DateOrders)")                                               AS year_month,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(SUM("Sales") / COUNT(DISTINCT "Order Id"), 2)                                        AS avg_order_value_gross,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped
FROM supply_chain
WHERE strftime('%m', "order date (DateOrders)") = '01'
GROUP BY year_month
ORDER BY year_month;
