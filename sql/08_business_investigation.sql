-- ============================================================================
-- STAGE 4: 08_business_investigation.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Deep-dive investigative queries addressing anomalies and structural
--          patterns uncovered in Stages 2 & 3 (order realization gap, rolling
--          market coverage, late-2017 catalog shift, Electronics dual IDs,
--          0.06 discount-rate rounding, and negative-profit consistency).
-- ============================================================================

-- QUERY 8.1: order_status_revenue_realization | Separate finalized, open, and canceled/suspected-fraud revenue
SELECT
    CASE
        WHEN "Order Status" IN ('COMPLETE', 'CLOSED') THEN '1. Finalized (COMPLETE / CLOSED)'
        WHEN "Order Status" IN ('CANCELED', 'SUSPECTED_FRAUD') THEN '3. Non-Realized (CANCELED / SUSPECTED_FRAUD)'
        ELSE '2. Open / In-Progress'
    END                                                                                        AS realization_group,
    "Order Status"                                                                             AS order_status,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(100.0 * SUM("Sales") / (SELECT SUM("Sales") FROM supply_chain), 2)                   AS gross_sales_share_pct,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct
FROM supply_chain
GROUP BY realization_group, "Order Status"
ORDER BY realization_group, gross_sales DESC;

-- QUERY 8.2: rolling_market_month_coverage | Verify which calendar months each Market is active in the dataset
SELECT
    "Market" AS market,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '01' THEN 1 ELSE 0 END) AS m01,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '02' THEN 1 ELSE 0 END) AS m02,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '03' THEN 1 ELSE 0 END) AS m03,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '04' THEN 1 ELSE 0 END) AS m04,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '05' THEN 1 ELSE 0 END) AS m05,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '06' THEN 1 ELSE 0 END) AS m06,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '07' THEN 1 ELSE 0 END) AS m07,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '08' THEN 1 ELSE 0 END) AS m08,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '09' THEN 1 ELSE 0 END) AS m09,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '10' THEN 1 ELSE 0 END) AS m10,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '11' THEN 1 ELSE 0 END) AS m11,
    SUM(CASE WHEN strftime('%m', "order date (DateOrders)") = '12' THEN 1 ELSE 0 END) AS m12
FROM supply_chain
GROUP BY "Market"
ORDER BY "Market";

-- QUERY 8.3: late_2017_catalog_shift | Confirm department mix shift explaining Oct 2017 – Jan 2018 revenue drop
SELECT
    strftime('%Y-%m', "order date (DateOrders)") AS year_month,
    "Department Name" AS department_name,
    COUNT(*) AS order_items,
    COUNT(DISTINCT "Order Id") AS unique_orders,
    ROUND(SUM("Sales"), 2) AS gross_sales,
    ROUND(AVG("Product Price"), 2) AS avg_unit_price
FROM supply_chain
WHERE strftime('%Y-%m', "order date (DateOrders)") BETWEEN '2017-09' AND '2018-01'
GROUP BY year_month, "Department Name"
ORDER BY year_month, gross_sales DESC;

-- QUERY 8.4: electronics_dual_category_id | Audit why 'Electronics' maps to two distinct Category Ids (13 and 37)
SELECT
    "Category Name" AS category_name,
    "Category Id" AS category_id,
    "Department Name" AS department_name,
    COUNT(DISTINCT "Product Card Id") AS product_count,
    COUNT(*) AS order_items,
    ROUND(SUM("Sales"), 2) AS gross_sales,
    ROUND(SUM("Benefit per order"), 2) AS total_profit
FROM supply_chain
WHERE "Category Name" = 'Electronics'
GROUP BY "Category Name", "Category Id", "Department Name"
ORDER BY "Category Id";

-- QUERY 8.5: discount_rate_rounding_audit | Confirm upstream 0.06 discount-rate rounding anomaly (10,029 rows)
SELECT
    ROUND("Order Item Discount Rate", 4) AS discount_rate,
    COUNT(*) AS mismatched_rows,
    ROUND(AVG("Order Item Discount" / NULLIF("Sales", 0)), 5) AS implied_actual_rate_avg,
    ROUND(MAX(ABS("Order Item Discount" - ("Sales" * "Order Item Discount Rate"))), 4) AS max_abs_dollar_diff
FROM supply_chain
WHERE ABS("Order Item Discount" - ("Sales" * "Order Item Discount Rate")) > 0.02
GROUP BY discount_rate
ORDER BY mismatched_rows DESC;

-- QUERY 8.6: suspected_fraud_by_payment_type | Check fraud and cancellation concentration by payment method
SELECT
    "Type" AS payment_type,
    COUNT(*) AS total_items,
    COUNT(DISTINCT "Order Id") AS unique_orders,
    SUM(CASE WHEN "Order Status" = 'SUSPECTED_FRAUD' THEN 1 ELSE 0 END) AS suspected_fraud_items,
    ROUND(100.0 * SUM(CASE WHEN "Order Status" = 'SUSPECTED_FRAUD' THEN 1 ELSE 0 END) / COUNT(*), 2) AS suspected_fraud_pct,
    SUM(CASE WHEN "Order Status" = 'CANCELED' THEN 1 ELSE 0 END) AS canceled_items,
    ROUND(100.0 * SUM(CASE WHEN "Order Status" = 'CANCELED' THEN 1 ELSE 0 END) / COUNT(*), 2) AS canceled_pct,
    ROUND(SUM("Sales"), 2) AS gross_sales
FROM supply_chain
GROUP BY "Type"
ORDER BY suspected_fraud_items DESC;
