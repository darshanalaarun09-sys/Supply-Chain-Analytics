-- ============================================================================
-- STAGE 4: 05_customer_segment_analysis.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Compare Consumer, Corporate, and Home Office segments across sales,
--          profit, margins, unique orders, true order-level AOV, and delivery
--          reliability.
-- ============================================================================

-- QUERY 5.1: customer_segment_summary | Complete segment KPIs (sales, profit, orders, AOV, delivery)
WITH order_level_seg AS (
    SELECT
        "Order Id",
        "Customer Segment" AS customer_segment,
        SUM("Sales") AS order_gross_sales,
        SUM("Order Item Total") AS order_net_sales,
        SUM("Benefit per order") AS order_profit
    FROM supply_chain
    GROUP BY "Order Id", "Customer Segment"
),
seg_order_kpis AS (
    SELECT
        customer_segment,
        COUNT(*) AS unique_orders,
        ROUND(AVG(order_gross_sales), 2) AS avg_order_value_gross,
        ROUND(AVG(order_net_sales), 2) AS avg_order_value_net,
        ROUND(AVG(order_profit), 2) AS avg_profit_per_order,
        SUM(CASE WHEN order_profit < 0 THEN 1 ELSE 0 END) AS negative_profit_orders
    FROM order_level_seg
    GROUP BY customer_segment
)
SELECT
    sc."Customer Segment"                                                                      AS customer_segment,
    COUNT(*)                                                                                   AS order_items,
    ok.unique_orders,
    COUNT(DISTINCT sc."Customer Id")                                                           AS unique_customers,
    SUM(sc."Order Item Quantity")                                                              AS total_quantity,
    ROUND(SUM(sc."Sales"), 2)                                                                  AS gross_sales,
    ROUND(100.0 * SUM(sc."Sales") / (SELECT SUM("Sales") FROM supply_chain), 2)                AS gross_sales_share_pct,
    ROUND(SUM(sc."Order Item Total"), 2)                                                       AS net_sales,
    ROUND(SUM(sc."Benefit per order"), 2)                                                      AS total_profit,
    ROUND(100.0 * SUM(sc."Benefit per order") / (SELECT SUM("Benefit per order") FROM supply_chain), 2) AS profit_share_pct,
    ROUND(100.0 * SUM(sc."Benefit per order") / SUM(sc."Order Item Total"), 2)                 AS net_profit_margin_pct,
    ok.avg_order_value_gross,
    ok.avg_order_value_net,
    ok.avg_profit_per_order,
    ok.negative_profit_orders,
    ROUND(100.0 * SUM(CASE WHEN sc."Benefit per order" < 0 THEN 1 ELSE 0 END) / COUNT(*), 2)   AS negative_profit_item_pct,
    SUM(CASE WHEN sc."Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)               AS shipped_items,
    ROUND(100.0 * SUM(CASE WHEN sc."Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_pct_all,
    ROUND(100.0 * SUM(CASE WHEN sc."Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN sc."Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)   AS late_pct_shipped,
    ROUND(AVG(sc."Days for shipping (real)"), 3)                                               AS avg_actual_days,
    ROUND(AVG(sc."Days for shipment (scheduled)"), 3)                                          AS avg_scheduled_days
FROM supply_chain sc
INNER JOIN seg_order_kpis ok
    ON sc."Customer Segment" = ok.customer_segment
GROUP BY sc."Customer Segment"
ORDER BY gross_sales DESC;

-- QUERY 5.2: segment_by_shipping_mode | Check whether segments differ in shipping mode mix or SLA misses
SELECT
    "Customer Segment"                                                                         AS customer_segment,
    "Shipping Mode"                                                                            AS shipping_mode,
    COUNT(*)                                                                                   AS order_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(SUM("Sales"), 2)                                                                     AS gross_sales,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped
FROM supply_chain
GROUP BY "Customer Segment", "Shipping Mode"
ORDER BY "Customer Segment", order_items DESC;
