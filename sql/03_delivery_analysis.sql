-- ============================================================================
-- STAGE 4: 03_delivery_analysis.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Evaluate delivery SLA performance (late, exact on-time, advance,
--          canceled shipping) at row, order, shipping-mode, market, region,
--          and monthly levels. Always separates shipped vs. canceled records.
-- ============================================================================

-- QUERY 3.1: overall_delivery_performance | Overall line-item delivery breakdown (all vs. shipped non-canceled)
SELECT
    COUNT(*)                                                                                   AS total_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)                  AS shipped_items,
    SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)                       AS late_items,
    SUM(CASE WHEN "Delivery Status" = 'Shipping on time' THEN 1 ELSE 0 END)                    AS on_time_items,
    SUM(CASE WHEN "Delivery Status" = 'Advance shipping' THEN 1 ELSE 0 END)                    AS advance_items,
    SUM(CASE WHEN "Delivery Status" = 'Shipping canceled' THEN 1 ELSE 0 END)                   AS canceled_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_pct_all_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Shipping on time' THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_pct_all_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Advance shipping' THEN 1 ELSE 0 END) / COUNT(*), 2) AS advance_pct_all_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Shipping canceled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS canceled_pct_all_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" IN ('Shipping on time', 'Advance shipping') THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS on_time_or_early_pct_shipped,
    ROUND(AVG("Days for shipping (real)"), 3)                                                  AS avg_actual_days_all,
    ROUND(AVG("Days for shipment (scheduled)"), 3)                                             AS avg_scheduled_days_all,
    ROUND(AVG("Days for shipping (real)" - "Days for shipment (scheduled)"), 3)                AS avg_delay_days_all
FROM supply_chain;

-- QUERY 3.2: order_level_delivery_check | Verify consistency and compute true order-level delivery rates
WITH order_delivery AS (
    SELECT
        "Order Id",
        MIN("Delivery Status") AS delivery_status,
        COUNT(DISTINCT "Delivery Status") AS status_variants
    FROM supply_chain
    GROUP BY "Order Id"
)
SELECT
    COUNT(*)                                                                               AS unique_orders,
    SUM(CASE WHEN status_variants > 1 THEN 1 ELSE 0 END)                                   AS orders_with_mixed_status,
    SUM(CASE WHEN delivery_status != 'Shipping canceled' THEN 1 ELSE 0 END)                AS shipped_orders,
    SUM(CASE WHEN delivery_status = 'Late delivery' THEN 1 ELSE 0 END)                     AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS order_late_pct_all,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN delivery_status != 'Shipping canceled' THEN 1 ELSE 0 END), 2)    AS order_late_pct_shipped
FROM order_delivery;

-- QUERY 3.3: delivery_by_shipping_mode | Compare all four shipping tiers (actual vs. scheduled, late %)
SELECT
    "Shipping Mode"                                                                            AS shipping_mode,
    COUNT(*)                                                                                   AS total_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM supply_chain), 2)                           AS volume_share_pct,
    SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)                  AS shipped_items,
    SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)                       AS late_items,
    SUM(CASE WHEN "Delivery Status" = 'Shipping on time' THEN 1 ELSE 0 END)                    AS on_time_items,
    SUM(CASE WHEN "Delivery Status" = 'Advance shipping' THEN 1 ELSE 0 END)                    AS advance_items,
    SUM(CASE WHEN "Delivery Status" = 'Shipping canceled' THEN 1 ELSE 0 END)                   AS canceled_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_pct_all,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped,
    ROUND(AVG("Days for shipment (scheduled)"), 3)                                             AS avg_scheduled_days,
    ROUND(AVG(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN "Days for shipping (real)" END), 3) AS avg_actual_days_shipped,
    ROUND(AVG(CASE WHEN "Delivery Status" != 'Shipping canceled'
                   THEN "Days for shipping (real)" - "Days for shipment (scheduled)" END), 3)  AS avg_delay_days_shipped
FROM supply_chain
GROUP BY "Shipping Mode"
ORDER BY late_pct_shipped DESC;

-- QUERY 3.4: shipping_tier_comparison_3modes | Focused comparison of First Class, Second Class, and Standard Class
SELECT
    "Shipping Mode"                                                                            AS shipping_mode,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)                  AS shipped_items,
    SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)                       AS late_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / (SELECT COUNT(*) FROM supply_chain WHERE "Delivery Status" = 'Late delivery'), 2)  AS share_of_all_late_items_pct,
    AVG("Days for shipment (scheduled)")                                                       AS scheduled_days,
    ROUND(AVG(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN "Days for shipping (real)" END), 3) AS actual_days_shipped,
    MIN(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN "Days for shipping (real)" END) AS min_actual_days_shipped,
    MAX(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN "Days for shipping (real)" END) AS max_actual_days_shipped
FROM supply_chain
WHERE "Shipping Mode" IN ('First Class', 'Second Class', 'Standard Class')
GROUP BY "Shipping Mode"
ORDER BY scheduled_days ASC;

-- QUERY 3.5: delivery_by_market | Market-level delivery reliability and average delay
SELECT
    "Market"                                                                                   AS market,
    COUNT(*)                                                                                   AS total_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)                  AS shipped_items,
    SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)                       AS late_items,
    SUM(CASE WHEN "Delivery Status" = 'Shipping canceled' THEN 1 ELSE 0 END)                   AS canceled_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_pct_all,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped,
    ROUND(AVG("Days for shipping (real)"), 3)                                                  AS avg_actual_days,
    ROUND(AVG("Days for shipment (scheduled)"), 3)                                             AS avg_scheduled_days,
    ROUND(AVG("Days for shipping (real)" - "Days for shipment (scheduled)"), 3)                AS avg_delay_days
FROM supply_chain
GROUP BY "Market"
ORDER BY late_pct_shipped DESC;

-- QUERY 3.6: delivery_by_region | Region-level (all 23 regions) delivery SLA performance
SELECT
    "Order Region"                                                                             AS order_region,
    "Market"                                                                                   AS market,
    COUNT(*)                                                                                   AS total_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)                  AS shipped_items,
    SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)                       AS late_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_pct_all,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped,
    ROUND(AVG("Days for shipping (real)"), 3)                                                  AS avg_actual_days,
    ROUND(AVG("Days for shipment (scheduled)"), 3)                                             AS avg_scheduled_days,
    ROUND(AVG("Days for shipping (real)" - "Days for shipment (scheduled)"), 3)                AS avg_delay_days
FROM supply_chain
GROUP BY "Order Region", "Market"
ORDER BY late_pct_shipped DESC;

-- QUERY 3.7: monthly_delivery_delay_trends | Year-month trend in shipping duration and late delivery %
SELECT
    strftime('%Y-%m', "order date (DateOrders)")                                               AS year_month,
    COUNT(*)                                                                                   AS total_items,
    COUNT(DISTINCT "Order Id")                                                                 AS unique_orders,
    SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END)                  AS shipped_items,
    SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)                       AS late_items,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_pct_all,
    ROUND(100.0 * SUM(CASE WHEN "Delivery Status" = 'Late delivery' THEN 1 ELSE 0 END)
          / SUM(CASE WHEN "Delivery Status" != 'Shipping canceled' THEN 1 ELSE 0 END), 2)      AS late_pct_shipped,
    ROUND(AVG("Days for shipping (real)"), 3)                                                  AS avg_actual_days,
    ROUND(AVG("Days for shipment (scheduled)"), 3)                                             AS avg_scheduled_days,
    ROUND(AVG("Days for shipping (real)" - "Days for shipment (scheduled)"), 3)                AS avg_delay_days
FROM supply_chain
GROUP BY year_month
ORDER BY year_month;
