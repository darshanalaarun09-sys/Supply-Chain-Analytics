# Stage 4: SQL Database Data Dictionary

**Database Path:** `data/processed/supply_chain.db` (SQLite 3, **108.09 MB**, git-ignored)  
**Table Name:** `supply_chain`  
**Rows:** **180,519** (granularity: 1 row per order line item, `Order Item Id`)  
**Columns:** **39** (exact cleaned schema from Stage 2; **0 PII columns**)  
**Rebuild Script:** [sql/01_database_setup.py](../sql/01_database_setup.py)

---

## 1. Table Schema (`supply_chain`)

| # | Column Name | SQLite Type | Nullable | Key / Notes |
|---:|---|---|---|---|
| 1 | `Type` | `TEXT` | No | Payment method (`DEBIT`, `TRANSFER`, `PAYMENT`, `CASH`). |
| 2 | `Days for shipping (real)` | `INTEGER` | No | Actual shipping days (`0–6`). Verified equal to calendar day diff. |
| 3 | `Days for shipment (scheduled)` | `INTEGER` | No | Scheduled/promised shipping days (`0, 1, 2, 4`). |
| 4 | `Benefit per order` | `REAL` | No | Line-item profit in USD (can be negative; exact duplicate `Order Profit Per Order` removed in Stage 2). |
| 5 | `Delivery Status` | `TEXT` | No | `Late delivery`, `Advance shipping`, `Shipping on time`, `Shipping canceled`. |
| 6 | `Late_delivery_risk` | `INTEGER` | No | Binary flag (`1` = Late delivery, `0` = otherwise; matches `Delivery Status` 100%). |
| 7 | `Category Id` | `INTEGER` | No | Product category ID (51 distinct IDs; `'Electronics'` has IDs `13` and `37`). |
| 8 | `Category Name` | `TEXT` | No | Product category name (50 distinct, whitespace normalized). |
| 9 | `Customer City` | `TEXT` | No | Customer city (coarse geography). |
| 10 | `Customer Country` | `TEXT` | No | `'EE. UU.'` or `'Puerto Rico'` (source labels retained). |
| 11 | `Customer Id` | `INTEGER` | No | Pseudonymous customer key (`20,652` unique). |
| 12 | `Customer Segment` | `TEXT` | No | `Consumer`, `Corporate`, `Home Office`. |
| 13 | `Customer State` | `TEXT` | No | Customer state/territory code. |
| 14 | `Customer Zipcode` | `INTEGER` | **Yes** | **3 SQL `NULL`s**; codes `< 10000` lost leading zeros upstream. |
| 15 | `Department Id` | `INTEGER` | No | Store department ID (`11` unique). |
| 16 | `Department Name` | `TEXT` | No | Store department name (whitespace normalized). |
| 17 | `Latitude` | `REAL` | No | Customer-side latitude (`-33.9376` to `48.7819`). |
| 18 | `Longitude` | `REAL` | No | Customer-side longitude (`-158.0260` to `115.2631`). |
| 19 | `Market` | `TEXT` | No | Global market (`5` unique: `Europe`, `LATAM`, `Pacific Asia`, `USCA`, `Africa`). |
| 20 | `Order City` | `TEXT` | No | Fulfillment destination city (UTF-8 decoded from `cp1252`). |
| 21 | `Order Country` | `TEXT` | No | Fulfillment destination country (`164` unique). |
| 22 | `order date (DateOrders)` | `TEXT` | No | ISO-8601 timestamp (`YYYY-MM-DD HH:MM:SS`; `2015-01-01` to `2018-01-31`). |
| 23 | `Order Id` | `INTEGER` | No | Customer order key (`65,752` unique — always use `COUNT(DISTINCT "Order Id")`). |
| 24 | `Order Item Discount` | `REAL` | No | Dollar discount applied to line item. |
| 25 | `Order Item Discount Rate` | `REAL` | No | Discount rate (`0.00–0.25`; note `0.06` actually reflects `~0.055` rounded). |
| 26 | `Order Item Id` | `INTEGER` | **No** | **`PRIMARY KEY`** — unique line-item identifier (`180,519` unique). |
| 27 | `Order Item Profit Ratio` | `REAL` | No | Line-item profit ratio (`-2.75` to `0.50`). |
| 28 | `Order Item Quantity` | `INTEGER` | No | Units ordered (`1–5`). |
| 29 | `Sales` | `REAL` | No | Gross line-item sales before discount (`Product Price × Qty`). |
| 30 | `Order Item Total` | `REAL` | No | Net line-item sales after discount (`Sales − Order Item Discount`). |
| 31 | `Order Region` | `TEXT` | No | Geographic sub-region (`23` unique, whitespace normalized). |
| 32 | `Order State` | `TEXT` | No | Destination state/province (UTF-8 decoded from `cp1252`). |
| 33 | `Order Status` | `TEXT` | No | Workflow status (`9` values incl. `COMPLETE`, `CLOSED`, `PENDING_PAYMENT`, `SUSPECTED_FRAUD`, `CANCELED`). |
| 34 | `Order Zipcode` | `INTEGER` | **Yes** | **155,679 SQL `NULL`s (86.24% sparse)**; populated for 24,840 US rows. |
| 35 | `Product Card Id` | `INTEGER` | No | Product SKU key (`118` unique). |
| 36 | `Product Name` | `TEXT` | No | Product commercial name (whitespace normalized). |
| 37 | `Product Price` | `REAL` | No | Catalog unit price in USD. |
| 38 | `shipping date (DateOrders)` | `TEXT` | No | ISO-8601 timestamp (`YYYY-MM-DD HH:MM:SS`; `2015-01-03` to `2018-02-06`). |
| 39 | `Shipping Mode` | `TEXT` | No | `Standard Class`, `Second Class`, `First Class`, `Same Day`. |

---

## 2. Analytical Indexes Created (11 Total)

| Index Name | Indexed Column(s) | Purpose |
|---|---|---|
| `idx_sc_order_id` | `"Order Id"` | Speeds `COUNT(DISTINCT "Order Id")` and order-level CTE aggregations. |
| `idx_sc_customer_id` | `"Customer Id"` | Speeds customer cohort and frequency analyses. |
| `idx_sc_product_card_id` | `"Product Card Id"` | Speeds SKU grouping and Pareto rankings. |
| `idx_sc_category_id` | `"Category Id"` | Speeds category audits (e.g., `Electronics` dual IDs). |
| `idx_sc_order_date` | `"order date (DateOrders)"` | Speeds time-series filtering and range scans. |
| `idx_sc_market_region` | `"Market", "Order Region"` | Composite index for regional rollups and rankings. |
| `idx_sc_shipping_mode` | `"Shipping Mode"` | Speeds delivery SLA tier comparisons. |
| `idx_sc_delivery_status` | `"Delivery Status"` | Speeds shipped vs. canceled conditional aggregations. |
| `idx_sc_order_status` | `"Order Status"` | Speeds realization/fraud status filtering. |
| `idx_sc_customer_segment` | `"Customer Segment"` | Speeds segment KPI comparisons. |
| `idx_sc_dept_category` | `"Department Name", "Category Name"` | Composite index for department/category rollups. |

*(Plus SQLite's implicit unique primary-key index backing `"Order Item Id"`.)*
