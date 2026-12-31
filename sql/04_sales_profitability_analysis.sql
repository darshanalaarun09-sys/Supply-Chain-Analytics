-- ============================================================================
-- STAGE 4: 04_sales_profitability_analysis.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Analyze gross sales, net sales, discounts, profit, margins,
--          negative-profit exposure across markets, regions, categories,
--          products, discount bands, and order statuses.
-- ============================================================================

-- QUERY 4.1: overall_sales_profitability | Portfolio-level revenue, discount, profit, and order-level AOV
SELECT
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Order Item Discount"), 2)                                                       AS total_discount,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Sales"), 2)                                  AS profit_margin_gross_pct,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS profit_margin_net_pct,
    ROUND(SUM("Sales") / COUNT(DISTINCT "Order Id"), 2)                                        AS avg_order_value_gross,
    ROUND(SUM("Order Item Total") / COUNT(DISTINCT "Order Id"), 2)                             AS avg_order_value_net,
    ROUND(SUM("Benefit per order") / COUNT(*), 2)                                              AS avg_profit_per_item,
    ROUND(SUM("Benefit per order") / COUNT(DISTINCT "Order Id"), 2)                            AS avg_profit_per_order,
    SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END)                                   AS negative_profit_items,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct,
    ROUND(SUM(CASE WHEN "Benefit per order" < 0 THEN "Benefit per order" ELSE 0 END), 2)       AS total_negative_profit_loss
FROM supply_chain;

-- QUERY 4.2: sales_profit_by_market | Sales share, margin, and loss-item rate by Market
SELECT
    "Market"                                                                                   AS market,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(100.0 * SUM("Sales") / (SELECT SUM("Sales") FROM supply_chain), 2)                   AS gross_sales_share_pct,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct
FROM supply_chain
GROUP BY "Market"
ORDER BY gross_sales DESC;

-- QUERY 4.3: sales_profit_by_region | Sales, profit, margin, and loss-item rate across all 23 Order Regions
SELECT
    "Order Region"                                                                             AS order_region,
    "Market"                                                                                   AS market,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(100.0 * SUM("Sales") / (SELECT SUM("Sales") FROM supply_chain), 2)                   AS gross_sales_share_pct,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct
FROM supply_chain
GROUP BY "Order Region", "Market"
ORDER BY gross_sales DESC;

-- QUERY 4.4: sales_profit_by_category | Category-level sales, units, profit, and margin (all 50 categories)
SELECT
    "Category Name"                                                                            AS category_name,
    "Department Name"                                                                          AS department_name,
    COUNT(DISTINCT "Category Id")                                                              AS distinct_category_ids,
    COUNT(DISTINCT "Product Card Id")                                                          AS product_count,
    COUNT(*)                                                                                   AS order_items,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct
FROM supply_chain
GROUP BY "Category Name", "Department Name"
ORDER BY gross_sales DESC;

-- QUERY 4.5: top10_products_by_sales | Top 10 revenue-generating SKUs with share of portfolio sales
SELECT
    "Product Card Id"                                                                          AS product_card_id,
    "Product Name"                                                                             AS product_name,
    "Category Name"                                                                            AS category_name,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(100.0 * SUM("Sales") / (SELECT SUM("Sales") FROM supply_chain), 2)                   AS gross_sales_share_pct,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct
FROM supply_chain
GROUP BY "Product Card Id", "Product Name", "Category Name"
ORDER BY gross_sales DESC
LIMIT 10;

-- QUERY 4.6: top10_products_by_profit | Top 10 profit-generating SKUs with share of portfolio profit
SELECT
    "Product Card Id"                                                                          AS product_card_id,
    "Product Name"                                                                             AS product_name,
    "Category Name"                                                                            AS category_name,
    SUM("Order Item Quantity")                                                                 AS total_quantity,
    COUNT(*)                                                                                   AS order_items,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / (SELECT SUM("Benefit per order") FROM supply_chain), 2) AS profit_share_pct,
    ROUND(AVG("Benefit per order"), 2)                                                         AS avg_profit_per_item,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct
FROM supply_chain
GROUP BY "Product Card Id", "Product Name", "Category Name"
ORDER BY total_profit DESC
LIMIT 10;

-- QUERY 4.7: negative_profit_products | Identify products with negative cumulative profit using HAVING
SELECT
    "Product Card Id"                                                                          AS product_card_id,
    "Product Name"                                                                             AS product_name,
    "Category Name"                                                                            AS category_name,
    "Department Name"                                                                          AS department_name,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(AVG("Product Price"), 2)                                                             AS avg_unit_price,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END)                                   AS negative_profit_items,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct
FROM supply_chain
GROUP BY "Product Card Id", "Product Name", "Category Name", "Department Name"
HAVING SUM("Benefit per order") < 0
ORDER BY total_profit ASC;

-- QUERY 4.8: discount_vs_profitability | Banded discount-rate view (association only, not causation)
SELECT
    CASE
        WHEN "Order Item Discount Rate" = 0 THEN '1. 0% (No Discount)'
        WHEN "Order Item Discount Rate" <= 0.05 THEN '2. 0.01%–5%'
        WHEN "Order Item Discount Rate" <= 0.10 THEN '3. 5.01%–10%'
        WHEN "Order Item Discount Rate" <= 0.15 THEN '4. 10.01%–15%'
        WHEN "Order Item Discount Rate" <= 0.20 THEN '5. 15.01%–20%'
        ELSE '6. 20.01%–25%'
    END                                                                                        AS discount_band,
    COUNT(*)                                                                                   AS order_items,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(SUM("Order Item Discount"), 2)                                                       AS total_discount,
    ROUND(SUM("Order Item Total"), 2)                                                          AS net_sales,
    ROUND(SUM("Benefit per order"), 2)                                                         AS total_profit,
    ROUND(AVG("Benefit per order"), 2)                                                         AS avg_profit_per_item,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Sales"), 2)                                  AS gross_profit_margin_pct,
    ROUND(100.0 * SUM("Benefit per order") / SUM("Order Item Total"), 2)                       AS net_profit_margin_pct,
    ROUND(100.0 * SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)      AS negative_profit_item_pct
FROM supply_chain
GROUP BY discount_band
ORDER BY discount_band;
