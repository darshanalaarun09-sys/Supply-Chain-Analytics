-- ============================================================================
-- STAGE 4: 02_data_validation.sql
-- Project: Supply Chain Analytics & Optimization
-- Purpose: Reconcile SQLite table 'supply_chain' against Stage 2 & Stage 3
--          Python baselines without forcing or masking any discrepancies.
-- Engine:  SQLite 3
-- ============================================================================

-- QUERY 2.1: core_kpi_reconciliation | Verify core row counts, totals, and date boundaries
SELECT
    COUNT(*)                                                                  AS total_records,
    COUNT(DISTINCT "Order Item Id")                                           AS unique_order_item_ids,
    COUNT(DISTINCT "Order Id")                                                AS unique_orders,
    COUNT(DISTINCT "Customer Id")                                             AS unique_customers,
    COUNT(DISTINCT "Product Card Id")                                         AS unique_products,
    COUNT(DISTINCT "Category Name")                                           AS unique_categories,
    COUNT(DISTINCT "Department Name")                                         AS unique_departments,
    SUM("Order Item Quantity")                                                AS total_quantity,
    ROUND(SUM("Sales"), 2)                                                    AS gross_sales,
    ROUND(SUM("Order Item Total"), 2)                                         AS net_sales,
    ROUND(SUM("Order Item Discount"), 2)                                      AS total_discount,
    ROUND(SUM("Benefit per order"), 2)                                        AS total_profit,
    SUM(CASE WHEN "Benefit per order" < 0 THEN 1 ELSE 0 END)                  AS negative_profit_items,
    MIN("order date (DateOrders)")                                            AS min_order_date,
    MAX("order date (DateOrders)")                                            AS max_order_date,
    MIN("shipping date (DateOrders)")                                         AS min_shipping_date,
    MAX("shipping date (DateOrders)")                                         AS max_shipping_date
FROM supply_chain;

-- QUERY 2.2: duplicate_order_item_id_check | Confirm primary-key uniqueness on Order Item Id
SELECT
    "Order Item Id",
    COUNT(*) AS occurrence_count
FROM supply_chain
GROUP BY "Order Item Id"
HAVING COUNT(*) > 1;

-- QUERY 2.3: duplicate_business_payload_check | Verify zero identical payloads excluding Order Item Id
SELECT
    COUNT(*) AS duplicate_payload_groups
FROM (
    SELECT
        "Order Id", "Product Card Id", "Order Item Quantity",
        "Order Item Discount", "Product Price", "Benefit per order",
        "order date (DateOrders)", "shipping date (DateOrders)"
    FROM supply_chain
    GROUP BY
        "Order Id", "Product Card Id", "Order Item Quantity",
        "Order Item Discount", "Product Price", "Benefit per order",
        "order date (DateOrders)", "shipping date (DateOrders)"
    HAVING COUNT(*) > 1
);

-- QUERY 2.4: missing_values_audit | Check SQL NULL counts across all analytical key columns
SELECT
    SUM(CASE WHEN "Order Item Id" IS NULL THEN 1 ELSE 0 END)            AS null_order_item_id,
    SUM(CASE WHEN "Order Id" IS NULL THEN 1 ELSE 0 END)                 AS null_order_id,
    SUM(CASE WHEN "Customer Id" IS NULL THEN 1 ELSE 0 END)              AS null_customer_id,
    SUM(CASE WHEN "Product Card Id" IS NULL THEN 1 ELSE 0 END)          AS null_product_card_id,
    SUM(CASE WHEN "order date (DateOrders)" IS NULL THEN 1 ELSE 0 END)  AS null_order_date,
    SUM(CASE WHEN "shipping date (DateOrders)" IS NULL THEN 1 ELSE 0 END) AS null_shipping_date,
    SUM(CASE WHEN "Sales" IS NULL THEN 1 ELSE 0 END)                    AS null_sales,
    SUM(CASE WHEN "Order Item Total" IS NULL THEN 1 ELSE 0 END)         AS null_net_sales,
    SUM(CASE WHEN "Benefit per order" IS NULL THEN 1 ELSE 0 END)        AS null_profit,
    SUM(CASE WHEN "Delivery Status" IS NULL THEN 1 ELSE 0 END)          AS null_delivery_status,
    SUM(CASE WHEN "Shipping Mode" IS NULL THEN 1 ELSE 0 END)            AS null_shipping_mode,
    SUM(CASE WHEN "Market" IS NULL THEN 1 ELSE 0 END)                   AS null_market,
    SUM(CASE WHEN "Order Region" IS NULL THEN 1 ELSE 0 END)             AS null_order_region,
    SUM(CASE WHEN "Customer Segment" IS NULL THEN 1 ELSE 0 END)         AS null_customer_segment,
    SUM(CASE WHEN "Customer Zipcode" IS NULL THEN 1 ELSE 0 END)         AS null_customer_zipcode,
    SUM(CASE WHEN "Order Zipcode" IS NULL THEN 1 ELSE 0 END)            AS null_order_zipcode
FROM supply_chain;

-- QUERY 2.5: date_consistency_check | Verify shipping date never precedes order date and matches real shipping days
SELECT
    COUNT(*)                                                                                   AS total_rows,
    SUM(CASE WHEN "shipping date (DateOrders)" < "order date (DateOrders)" THEN 1 ELSE 0 END) AS ship_before_order,
    SUM(CASE
        WHEN CAST(julianday(date("shipping date (DateOrders)")) - julianday(date("order date (DateOrders)")) AS INTEGER)
             = "Days for shipping (real)"
        THEN 1 ELSE 0
    END)                                                                                       AS exact_day_diff_matches
FROM supply_chain;

-- QUERY 2.6: numeric_bounds_check | Validate negative/zero values in prices, quantities, sales, and shipping days
SELECT
    SUM(CASE WHEN "Sales" <= 0 THEN 1 ELSE 0 END)                       AS non_positive_sales,
    SUM(CASE WHEN "Order Item Total" <= 0 THEN 1 ELSE 0 END)            AS non_positive_net_sales,
    SUM(CASE WHEN "Order Item Quantity" <= 0 THEN 1 ELSE 0 END)         AS non_positive_qty,
    SUM(CASE WHEN "Product Price" <= 0 THEN 1 ELSE 0 END)               AS non_positive_price,
    SUM(CASE WHEN "Order Item Discount" < 0 THEN 1 ELSE 0 END)          AS negative_discount,
    SUM(CASE WHEN "Days for shipping (real)" < 0 THEN 1 ELSE 0 END)     AS negative_actual_days,
    SUM(CASE WHEN "Days for shipment (scheduled)" < 0 THEN 1 ELSE 0 END) AS negative_scheduled_days,
    SUM(CASE WHEN "Latitude" < -90 OR "Latitude" > 90 THEN 1 ELSE 0 END) AS invalid_latitude,
    SUM(CASE WHEN "Longitude" < -180 OR "Longitude" > 180 THEN 1 ELSE 0 END) AS invalid_longitude
FROM supply_chain;
