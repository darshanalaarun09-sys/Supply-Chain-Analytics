# Stage 4: SQL Database Design & Business Analysis Report

**Project:** Supply Chain Analytics & Optimization  
**Engine:** SQLite 3 (`data/processed/supply_chain.db`, **108.09 MB**, `113,336,320` bytes)  
**Source CSV:** `data/processed/supply_chain_cleaned.csv` *(read-only, SHA-256 unchanged: `1f84b041ca2600fc...06f172a`)*  
**Queries Created & Executed:** **39 queries across 7 `.sql` files** (plus `01_database_setup.py`) — **39/39 passed**  
**Stage 3 vs. Stage 4 Reconciliation:** **33/33 KPIs matched exactly (`0` discrepancies)** — see [sql_validation_results.csv](../data/reports/sql_validation_results.csv)

---

## 1. Stage 3 vs. Stage 4 Reconciliation Highlights

| KPI | Stage 3 (Python) | Stage 4 (SQLite) | Status |
|---|---:|---:|---|
| Total Records (`Order Item Id`) | 180,519 | 180,519 | **MATCH** |
| Unique Orders (`Order Id`) | 65,752 | 65,752 | **MATCH** |
| Total Quantity | 384,079 | 384,079 | **MATCH** |
| Gross Sales | $36,784,735.01 | $36,784,735.01 | **MATCH** |
| Net Sales (After Discount) | $33,054,402.38 | $33,054,402.38 | **MATCH** |
| Total Discount | $3,730,378.40 | $3,730,378.40 | **MATCH** |
| Total Profit | $3,966,902.97 | $3,966,902.97 | **MATCH** |
| Net Profit Margin | 12.00% | 12.00% | **MATCH** |
| Avg Order Value (Gross / Net) | $559.45 / $502.71 | $559.45 / $502.71 | **MATCH** |
| Negative-Profit Items | 33,784 (18.71%) | 33,784 (18.71%) | **MATCH** |
| Duplicate `Order Item Id` / Payloads | 0 / 0 | 0 / 0 | **MATCH** |
| NULL `Customer Zipcode` / `Order Zipcode` | 3 / 155,679 | 3 / 155,679 | **MATCH** |
| Late Delivery % (All / Shipped) | 54.83% / 57.29% | 54.83% / 57.29% | **MATCH** |
| On-Time Exact / Advance % (All) | 17.84% / 23.04% | 17.84% / 23.04% | **MATCH** |
| Order-Level Late % (Shipped Orders) | 57.31% | 57.31% | **MATCH** |
| Avg Actual / Scheduled Days (All) | 3.498 / 2.932 | 3.498 / 2.932 | **MATCH** |
| Order Date Range | `2015-01-01 00:00:00` – `2018-01-31 23:38:00` | Identical | **MATCH** |

*(Full 33-row reconciliation table saved to `data/reports/sql_validation_results.csv`.)*

---

## 2. SQL Files & Query Inventory

| File | Queries | Analytical Scope & SQL Techniques |
|---|---:|---|
| `sql/01_database_setup.py` | Setup | Recreates `supply_chain.db`, enforces schema & PII guard, preserves SQL `NULL`s, builds 11 indexes, runs `ANALYZE`. |
| `sql/02_data_validation.sql` | 6 | Core KPIs, PK & payload duplicates, `NULL` audit, date consistency (`julianday`), numeric bounds. |
| `sql/03_delivery_analysis.sql` | 7 | Overall, order-level CTE consistency, shipping-mode SLA comparison, market/region/monthly trends. |
| `sql/04_sales_profitability_analysis.sql` | 8 | Portfolio revenue/margin, market/region/category/SKU rollups, `HAVING` negative-profit SKUs, `CASE WHEN` discount bands. |
| `sql/05_customer_segment_analysis.sql` | 2 | Multi-CTE `JOIN` for true order-level AOV by segment + segment × shipping mode breakdown. |
| `sql/06_time_series_analysis.sql` | 4 | 37-month series, yearly summary flagging partial-year `2018-01`, complete-year YoY (`LAG()`), apples-to-apples Jan 2015–2018 comparison. |
| `sql/07_advanced_sql_analysis.sql` | 6 | `ROW_NUMBER()` top 3 SKUs/market, `RANK()` + `CROSS JOIN` region SLA risk, `LAG()` MoM momentum, Pareto running sum, customer cohorts, high-value loss orders. |
| `sql/08_business_investigation.sql` | 6 | Revenue realization gap, rolling market-month coverage, late-2017 catalog shift, `Electronics` dual-ID audit, `0.06` discount rounding proof, fraud/cancellation by payment type. |

All 39 query outputs are exported as CSVs inside `data/reports/sql_business_results/`.

---

## 3. New Findings Uncovered in Stage 4 SQL Deep-Dives

*(Builds directly on the 12 insights from Stage 3 without duplicating them; correlations/associations do not prove causation.)*

1. **100% of `SUSPECTED_FRAUD` & `CANCELED` Occur on `TRANSFER` Payments (`Query 8.6`):**
   - `TRANSFER` (`49,883` items / `18,077` orders / `$10.19M` gross sales) accounts for **all 4,062 `SUSPECTED_FRAUD` items (8.14%)** and **all 3,692 `CANCELED` items (7.40%)** — a **15.54% combined non-realization rate**.
   - `DEBIT`, `PAYMENT`, and `CASH` each record **0.00%** suspected fraud and **0.00%** cancellations.
2. **Repeat Customers (4+ Orders) Generate 78.25% of Gross Sales (`Query 7.5`):**
   - **High-Frequency (7+ orders):** `2,253` customers (`10.91%`) → `$10.81M` sales (`$4,796.85`/customer, avg lifespan `778.7` days) and `$1.20M` profit.
   - **Frequent (4–6 orders):** `6,164` customers (`29.85%`) → `$17.98M` sales (`$2,916.39`/customer, avg lifespan `660.2` days) and `$1.88M` profit.
   - **One-Time (1 order):** `8,884` customers (`43.02%`) → `$2.79M` sales (`7.60%` share, `$314.57`/customer).
3. **Exact YoY Complete-Year Trajectory (`Query 6.3` & `Query 6.4`):**
   - **2016 vs. 2015:** Gross sales **-0.30%** (`$12.34M → $12.30M`), profit **-0.66%**, orders **-0.22%**.
   - **2017 vs. 2016:** Gross sales **-4.03%** (`$12.30M → $11.81M`), profit **-0.46%**, while unique orders **grew +4.83%** (`20,859 → 21,866`).
   - **Apples-to-apples January check (`2015-01` to `2018-01`):** Jan 2015–2017 were stable (`~$1.03M–$1.05M`, AOV `~$588–$590`), whereas **Jan 2018** jumped to **`2,123` orders** (`+21.7%` vs. Jan 2017) with gross sales **`$331.7K`** (`-67.8%`) and AOV **`$156.22`** due to the late-2017 catalog shift.
4. **Root Cause of `Electronics` Dual `Category Id`s (`Query 8.4`):**
   - `Category Id = 13` belongs to **`Footwear`** (`4` products, `1,127` items, `$115,355.25` sales).
   - `Category Id = 37` belongs to **`Outdoors`** (`7` products, `2,029` items, `$255,679.39` sales).
5. **Exact Mathematical Proof of the `0.06` Discount Rounding Artifact (`Query 8.5`):**
   - All **10,029** rows with `|Discount − Sales × Discount Rate| > $0.02` carry `Order Item Discount Rate = 0.06`, with an **implied actual average rate of `0.05500` (`5.5%`)** rounded up to 2 decimal places upstream.

---

## 4. Unresolved Issues & Documented Limitations

- **Order Zipcode sparsity:** `155,679` SQL `NULL` values (`86.24%`), preserved intact (only populated for US destinations).
- **Zip code leading zeros:** Integer storage trims leading zeros for codes `< 10000` (e.g., Puerto Rico `00725` stored as `725`); pad to 5 digits in Excel/Power BI display layers.
- **Pre-existing `?` characters:** Upstream export artifacts remain in `Order City` (130 rows) and `Order State` (293 rows).
- **Partial-year 2018 & rolling Market coverage:** `2018` includes January only; each Market appears only in a subset of calendar months (see `8_2_rolling_market_month_coverage.csv`).
- **Missing supplier & inventory data:** Not present in the DataCo source dataset — supplier scorecards and stock optimization remain out of scope unless supporting datasets are added later.
- **Upstream negative-profit drivers:** Cost-of-goods-sold and return-reason fields are unavailable, so root-cause explanation for the 33,784 negative-profit rows cannot be determined from this dataset alone.
