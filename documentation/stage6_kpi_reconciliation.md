# Stage 6 Final KPI Reconciliation Report (Read-Only Audit)

**Project:** Supply Chain Analytics & Optimization  
**Audit Scope:** Read-only reconciliation of **Stage 6 (Power BI PBIP/TMDL/PBIR)** against **Stage 3 (Python EDA)** and **Stage 4 (SQLite SQL)**.  
**Modification Check:** **No** source data, CSVs, DAX measures, TMDL files, relationships, or PBIR report visuals were modified during this audit. Only this report was generated.

> **Verification Boundary (Honest Status):**  
> I did **not** execute VertiPaq queries or read rendered visual values inside the live Power BI Desktop UI. Therefore, **every Stage 6 KPI is marked `NEEDS LIVE VALIDATION`** for its live rendered Power BI Desktop number — even where its Stage 3 vs. Stage 4 values, DAX formula logic, and PBIR visual bindings **PASS** static inspection.

---

## 1. Sources Inspected

- **Stage 3 (Python EDA):**
  - `data/reports/profitability_analysis.csv` (`Overall` row)
  - `data/reports/delivery_analysis.csv` (`Overall` row)
- **Stage 4 (SQLite SQL):**
  - `data/reports/sql_validation_results.csv` (33/33 `MATCH`)
  - `data/reports/sql_business_results/3_1_overall_delivery_performance.csv`
- **Stage 6 (Live Power BI Project on Disk):**
  - `powerbi/Supply_Chain_Analytics.SemanticModel/definition/model.tmdl`
  - `powerbi/Supply_Chain_Analytics.SemanticModel/definition/relationships.tmdl`
  - `powerbi/Supply_Chain_Analytics.SemanticModel/definition/expressions.tmdl`
  - `powerbi/Supply_Chain_Analytics.SemanticModel/definition/tables/_Measures.tmdl` (39 measures)
  - `Fact_OrderItems.tmdl`, `Dim_Date.tmdl`, `Dim_Product.tmdl`, `Dim_Customer.tmdl`, `Dim_Region.tmdl`
  - All 7 PBIR pages under `powerbi/Supply_Chain_Analytics.Report/definition/pages/` (**97 visual containers**, **133 field bindings**, **0 broken bindings**)

---

## 2. 12-KPI Reconciliation Table (Stage 3 vs. Stage 4 vs. Stage 6)

| # | KPI | Target Value | Stage 3 (Python EDA) | Stage 4 (SQLite) | Stage 6 DAX Measure (Live `_Measures.tmdl`) | PBIR Card Bound? | Formula / Binding Check | Overall Status |
|---:|---|---:|---:|---:|---|---|---|---|
| 1 | **Gross Sales** | `$36,784,735.01` | `$36,784,735.01` | `$36,784,735.01` | `SUM(Fact_OrderItems[Sales])` | Yes (Pages 1, 5, 7) | PASS (exact) | **NEEDS LIVE VALIDATION** |
| 2 | **Net Sales** | `$33,054,402.38` | `$33,054,402.38` | `$33,054,402.38` | `SUM(Fact_OrderItems[Order Item Total])` | Yes (Pages 1, 5) | PASS (exact) | **NEEDS LIVE VALIDATION** |
| 3 | **Total Profit** | `$3,966,902.97` | `$3,966,902.97` | `$3,966,902.97` | `SUM(Fact_OrderItems[Benefit per order])` | Yes (Pages 1, 5, 7) | PASS (exact) | **NEEDS LIVE VALIDATION** |
| 4 | **Net Profit Margin** | `12.00%` | `12.00%` | `12.00%` | `DIVIDE([Total Profit], [Net Sales], 0)` | Yes (Pages 1, 5) | PASS (exact) | **NEEDS LIVE VALIDATION** |
| 5 | **Unique Orders** | `65,752` | `65,752` | `65,752` | `DISTINCTCOUNT(Fact_OrderItems[Order Id])` | Yes (Pages 1, 6, 7) | PASS (true order-level) | **NEEDS LIVE VALIDATION** |
| 6 | **Total Order Items** | `180,519` | `180,519` | `180,519` | `COUNTROWS(Fact_OrderItems)` *(see Note C)* | Yes (Page 1) | PASS (equivalent on PK) | **NEEDS LIVE VALIDATION** |
| 7 | **Total Units Sold** | `384,079` | `384,079` | `384,079` | `SUM(Fact_OrderItems[Order Item Quantity])` | Yes (Page 1) | PASS (exact) | **NEEDS LIVE VALIDATION** |
| 8 | **Gross Average Order Value** | `$559.45` | `$559.45` | `$559.45` | `DIVIDE([Gross Sales], [Unique Orders], 0)` | Yes (Page 6) | PASS (true order-level) | **NEEDS LIVE VALIDATION** |
| 9 | **Shipped Late Delivery Rate** | `57.29%` | `57.29%` | `57.29%` | `DIVIDE([Late Delivery Items], [Shipped Items], 0)` | Yes (Pages 1, 2) | PASS (excludes canceled) | **NEEDS LIVE VALIDATION** |
| 10 | **Exact On-Time Delivery Rate** | `18.64%` | `18.64%` *(32,196/172,765)* | `18.64%` *(32,196/172,765)* | `DIVIDE([On-Time Items], [Shipped Items], 0)` | Yes (Page 2) | PASS (exact on-time only) | **NEEDS LIVE VALIDATION** |
| 11 | **Advance Delivery Rate** | `24.07%` | `24.07%` *(41,592/172,765)* | `24.07%` *(41,592/172,765)* | `DIVIDE([Advance Delivery Items], [Shipped Items], 0)` | Yes (Page 2) | PASS (early only) | **NEEDS LIVE VALIDATION** |
| 12 | **Average Shipping Delay** | `+0.565 days` | `+0.565` *(shipped)* | `+0.566` *(all; see Note A)* | `CALCULATE(AVERAGEX(Fact_OrderItems, [Days for shipping (real)] - [Days for shipment (scheduled)]), Delivery Status <> "Shipping canceled")` | Yes (Page 2) | PASS (shipped scope) | **NEEDS LIVE VALIDATION** |

*(Note: All 12 KPIs **PASS** Stage 3 vs. Stage 4 data reconciliation, and **0** KPIs failed DAX/binding checks. **Live Power BI Desktop values are `NEEDS LIVE VALIDATION`.**)*

---

## 3. Detailed Notes on Metric Definitions & Minor Discrepancies

- **Note A — `Average Shipping Delay` (`+0.565` shipped vs. `+0.566` all):**
  - Stage 3 `delivery_analysis.csv` reports **both**: `avg_delay_days_shipped = 0.565` and `avg_delay_days_all = 0.566`.
  - Stage 4 SQL `3_1_overall_delivery_performance.csv` exported `avg_delay_days_all = 0.566` (all `180,519` rows), while Stage 6 DAX filters `Delivery Status <> "Shipping canceled"` (`172,765` shipped items), matching Stage 3's shipped value **`+0.565` days**.
- **Note B — `Exact On-Time Delivery Rate` & `Advance Delivery Rate` denominators:**
  - `sql_validation_results.csv` logged the **all-item** shares (`17.84%` exact on-time, `23.04%` advance). Dividing `3_1_overall_delivery_performance.csv`'s exact counts by `shipped_items` (`172,765`) yields **`18.64%`** (`32,196 / 172,765`) and **`24.07%`** (`41,592 / 172,765`), matching Stage 3 and Stage 6 DAX (`18.64% + 24.07% = 42.71%` combined `On-Time or Early Rate`).
- **Note C — `Total Order Items` DAX expression:**
  - Live `_Measures.tmdl` currently uses `COUNTROWS(Fact_OrderItems)` (reverted when Power BI Desktop saved an earlier session). Because `Order Item Id` is non-null and unique across all `180,519` rows, `COUNTROWS` returns the exact same result as `COUNT(Fact_OrderItems[Order Item Id])`, though documentation should stay aligned.
- **Note D — Mixed denominator on `Avg Scheduled Shipping Days`:**
  - `Avg Actual Shipping Days` (`3.499`) and `Average Shipping Delay` (`+0.565`) exclude `"Shipping canceled"`, whereas **`Avg Scheduled Shipping Days`** (`2.932`) averages across **all** rows (including `7,754` canceled items). This does not affect any of the 12 core KPIs above, but should be noted if displayed side-by-side.
- **Note E — Optional KPI card omission:**
  - Measure **`On-Time or Early Rate`** (`42.71%`) exists in `_Measures.tmdl` but is not pinned to its own KPI card on Page 2 (which displays `Exact On-Time Delivery Rate` `18.64%` and `Advance Delivery Rate` `24.07%` separately).

---

## 4. Model, Relationship & Date Filtering Audit (Live Files on Disk)

| Check | Live State Observed | Assessment |
|---|---|---|
| **Star-schema relationships (4 core)** | `Fact_OrderItems['Order Date'] → Dim_Date[Date]`, `Fact_OrderItems[Product Card Id] → Dim_Product[Product Card Id]`, `Fact_OrderItems[Customer Id] → Dim_Customer[Customer Id]`, `Fact_OrderItems[Order Region] → Dim_Region[Order Region]` | **Functional** (`Many-to-One` defaults, single-direction), **but** live `relationships.tmdl` lacks explicit `isActive`/`fromCardinality`/`toCardinality`/`crossFilteringBehavior` lines and reverted `'Order Date'` instead of `OrderDateKey`. |
| **Date-only metadata** | Both `Fact_OrderItems['Order Date']` and `Dim_Date[Date]` have `dataType: dateTime` **and** `annotation UnderlyingDateTimeDataType = Date` (`formatString: yyyy-mm-dd`). | **PASS** — both sides represent Date-only keys. |
| **Auto Date/Time tables** | `model.tmdl` has `__PBI_TimeIntelligenceEnabled = 1` with 3 auto-generated hidden tables (`DateTableTemplate_7b3b6e2c...`, `LocalDateTable_56a14626...`, `LocalDateTable_c4d63146...`) and 2 extra relationships on raw datetime columns. | **Minor best-practice issue** (model bloat; `Dim_Date` is the intended calendar table). |
| **Portable CSV path** | `p_DataFolderPath` exists in `expressions.tmdl` (`data\processed`) and is referenced by all 4 CSV-backed tables (`Fact_OrderItems`, `Dim_Product`, `Dim_Customer`, `Dim_Region`). `Columns=39` is omitted in live Power BI-saved M queries. | **PASS** (0 hardcoded user paths outside `expressions.tmdl`). |
| **`_Measures` partition** | Live `_Measures.tmdl` contains **39 measures** (incl. 3 dynamic Top 10 / Loss-Making measures) and uses 1 hidden placeholder row `{{"_"}}`. | **PASS**. |
| **PBIR Visual Bindings** | **7 pages**, **97 visual containers**, **133 field bindings checked**, **0 broken bindings**. Page 4 includes `Top 10 Products by Gross Sales`, `Top 10 Products by Total Profit`, and `Loss-Making Products (Profit < 0)`. | **PASS**. |
| **Doc-vs-Disk drift** | `documentation/powerbi_dax_measures.md` and `documentation/powerbi_troubleshooting_report.md` reference `OrderDateKey` and `COUNT(Order Item Id)` from before Power BI Desktop saved the older open model state. | **Minor doc drift** (no functional impact on the 12 KPIs). |

---

## 5. Missing, Incorrect, or Inconsistent Measures Summary

- **Missing measures (of the 12 required KPIs):** **0** (all 12 exist in `_Measures.tmdl` and are bound to KPI cards).
- **Incorrect DAX aggregation logic (of the 12 required KPIs):** **0** (no row-level order double-counting, no canceled items polluting shipped SLA denominators, `Net Profit Margin` properly divides `Total Profit / Net Sales`).
- **Inconsistent items flagged (non-blocking):**
  1. `Avg Scheduled Shipping Days` averages **all** rows while `Avg Actual Shipping Days` and `Average Shipping Delay` filter **shipped** rows only.
  2. Live `relationships.tmdl` / `Fact_OrderItems.tmdl` use `'Order Date'` instead of `OrderDateKey` and omit explicit cardinality/active attributes.
  3. Auto Date/Time is still enabled (`__PBI_TimeIntelligenceEnabled = 1`), creating 3 hidden auto-date tables.
  4. Live `_Measures.tmdl` uses `COUNTROWS(Fact_OrderItems)` instead of `COUNT(Fact_OrderItems[Order Item Id])`.
  5. Documentation drift in `powerbi_dax_measures.md` / `powerbi_troubleshooting_report.md` regarding `OrderDateKey` and `COUNT(...)`.

---

## 6. Final Sign-Off Checklist (Inside Power BI Desktop)

Because automated inspection cannot read live VertiPaq card values, verify these exact numbers visually inside Power BI Desktop with **no slicers selected** after refreshing:
- `Gross Sales`: **$36,784,735.01** (or `$36.78M` formatted card)
- `Net Sales`: **$33,054,402.38** (or `$33.05M`)
- `Total Profit`: **$3,966,902.97** (or `$3.97M`)
- `Net Profit Margin`: **12.00%**
- `Unique Orders`: **65,752**
- `Total Order Items`: **180,519**
- `Total Units`: **384,079**
- `Average Order Value`: **$559.45**
- `Late Delivery Rate` (Shipped): **57.29%**
- `Exact On-Time Delivery Rate` (Shipped): **18.64%**
- `Advance Delivery Rate` (Shipped): **24.07%**
- `Average Shipping Delay` (Shipped): **+0.565**
