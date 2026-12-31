# Power BI Troubleshooting & Repair Report

**Project Location:** [powerbi/Supply_Chain_Analytics.pbip](../powerbi/Supply_Chain_Analytics.pbip)  
**Backup Location (Pre-Repair, 17 Files):** `<local-scratch-dir>\powerbi_backup_20261231\`  
**Source Dataset:** `data/processed/supply_chain_cleaned.csv` *(180,519 rows × 39 columns, untouched)*  
**Status:** **Repaired on disk & structurally verified — live Power BI Desktop Refresh, visual rendering & slicer testing still pending user confirmation in Power BI Desktop UI.**

> **Post-Save Note (Final Audit):** After Power BI Desktop saved an earlier open session, live files on disk currently show `Fact_OrderItems['Order Date'] → Dim_Date[Date]` (both carrying `UnderlyingDateTimeDataType = Date`), `Total Order Items = COUNTROWS(Fact_OrderItems)`, and **39 measures** in `_Measures.tmdl` (adding 3 dynamic Top 10 / Loss-Making measures for Page 4). See [stage6_kpi_reconciliation.md](stage6_kpi_reconciliation.md) and [final_project_audit.md](final_project_audit.md) for the exact live state.

> **Honesty & Verification Boundary:** Power BI Desktop (`2.161.851.0`) provides no headless COM/CLI API to open, refresh VertiPaq, click slicers, or read rendered visual values automatically. Every source-key, date, M-query, TMDL, relationship, DAX, and `report.json` binding check below was verified programmatically. Final interactive UI verification must be performed inside Power BI Desktop after opening the repaired `.pbip` and clicking **Refresh**.

---

## 1. Root Causes Identified

| Issue Observed | Root Cause Diagnosed |
|---|---|
| **KPI cards initially displayed `(Blank)`** | A text-based `.pbip` project ships without a cached VertiPaq `DataModel` (`cache.abf`). Until **Refresh** completes, all imported tables have `0` rows. |
| **Warning: *"Some of the tables have incomplete or no data"*** | `_Measures.tmdl` partition previously returned an **empty 0-row table** (`#table(..., {})`), which triggers Power BI's empty-table warning alongside unrefreshed tables before Refresh. |
| **Warning: *"One or more relationships have been modified and need to be refreshed manually"*** | `relationships.tmdl` omitted explicit relationship attributes (`isActive`, `fromCardinality`, `toCardinality`, `crossFilteringBehavior`, `securityFilteringBehavior`, `relyOnReferentialIntegrity`), and the date relationship referenced `'Order Date'` without `UnderlyingDateTimeDataType = Date` metadata. Combined with no pre-cached VertiPaq database on first `.pbip` open, Power BI Desktop flags relationships as needing manual refresh. |
| **Date key naming & Date-only annotation gap** | `Fact_OrderItems` named the date key `'Order Date'` instead of `OrderDateKey`, and neither `Fact_OrderItems[OrderDateKey]` nor `Dim_Date[Date]` declared `annotation UnderlyingDateTimeDataType = Date` (TMDL stores both `Date` and `DateTime` as `dataType: dateTime`; without that annotation Power BI treats them as `Date/Time`). |
| **Locale & typing order risks in M queries** | (a) `Dim_Date` called `Date.MonthName`, `Date.DayOfWeekName`, and `Date.ToText` without explicit `"en-US"` culture (risk on Indian-locale Windows); (b) `Dim_Product`, `Dim_Customer`, and `Dim_Region` executed `Table.Distinct` **before** `Table.TransformColumnTypes`; (c) `Csv.Document` omitted `Columns=39`. |
| **`Total Order Items` measure wording vs. PK** | Previously used `COUNTROWS(Fact_OrderItems)` instead of explicitly counting `Order Item Id`. |

---

## 2. Queries & TMDL Files Repaired

| File | Exact Repair Applied |
|---|---|
| `definition/tables/Fact_OrderItems.tmdl` | Added `Columns=39` to `Csv.Document`; renamed `'Order Date'` → **`OrderDateKey`** (`Date.From([#"order date (DateOrders)"])`, `type date`); added `annotation UnderlyingDateTimeDataType = Date`. |
| `definition/tables/Dim_Date.tmdl` | Added `annotation UnderlyingDateTimeDataType = Date` on `Date`; passed explicit `"en-US"` culture to `Table.TransformColumnTypes`, `Date.MonthName([Date], "en-US")`, `Date.DayOfWeekName([Date], "en-US")`, and `Date.ToText([Date], [Format="yyyy-MM", Culture="en-US"])`. |
| `definition/tables/Dim_Product.tmdl` | Added `Columns=39`; reordered **`Table.TransformColumnTypes(..., "en-US")` before `Table.Distinct`**. |
| `definition/tables/Dim_Customer.tmdl` | Added `Columns=39`; reordered **`Table.TransformColumnTypes(..., "en-US")` before `Table.Distinct`**. |
| `definition/tables/Dim_Region.tmdl` | Added `Columns=39`; reordered **`Table.TransformColumnTypes(..., "en-US")` → `Text.Trim` → `Table.Distinct`**. |
| `definition/relationships.tmdl` | Updated date relationship to **`Fact_OrderItems.OrderDateKey → Dim_Date.Date`**; explicitly declared `isActive: true`, `fromCardinality: many`, `toCardinality: one`, `crossFilteringBehavior: oneDirection`, `securityFilteringBehavior: oneDirection`, `relyOnReferentialIntegrity: false` on all 4 relationships. |
| `definition/tables/_Measures.tmdl` | Updated **`Total Order Items = COUNT(Fact_OrderItems[Order Item Id])`**; changed `_Measures` partition to 1 hidden placeholder row (`{{"_"}}`) to remove the 0-row empty-table warning; verified all **36 DAX measures** (incl. `Exact On-Time Delivery Rate`). |
| `definition/expressions.tmdl` | Verified `p_DataFolderPath` points to the local `Supply-Chain-Analytics\data\processed` folder (sanitized in repo as `C:\path\to\Supply-Chain-Analytics\data\processed`). |

*(Note: `report.json` was **preserved intact** — all 7 report pages, 96 visual containers, titles, corporate theme, and 5 slicers per page were left unchanged because all 131 field bindings checked out with 0 broken references.)*

---

## 3. Relationships Validated (4 Active, `Many-to-One`, Single-Direction)

| Relationship | From (Fact) | To (Dimension) | Key Type | Nulls | Unmatched | Dim Uniqueness | Cardinality / Filter |
|---|---|---|---|---:|---:|---|---|
| `rel_Fact_Date` | `Fact_OrderItems[OrderDateKey]` | `Dim_Date[Date]` | Date (`UnderlyingDateTimeDataType = Date`) | 0 | 0 | 1,127 / 1,127 | Many:1, Single, Active |
| `rel_Fact_Product` | `Fact_OrderItems[Product Card Id]` | `Dim_Product[Product Card Id]` | `int64` | 0 | 0 | 118 / 118 | Many:1, Single, Active |
| `rel_Fact_Customer` | `Fact_OrderItems[Customer Id]` | `Dim_Customer[Customer Id]` | `int64` | 0 | 0 | 20,652 / 20,652 | Many:1, Single, Active |
| `rel_Fact_Region` | `Fact_OrderItems[Order Region]` | `Dim_Region[Order Region]` | `string` | 0 | 0 | 23 / 23 | Many:1, Single, Active |

---

## 4. Before-and-After Validation Results

| Check | Before Repair | After Repair |
|---|---|---|
| Hardcoded user paths outside `expressions.tmdl` | Removed earlier | **0** |
| Explicit `Columns=39` in CSV M queries | Missing | **4 / 4 CSV tables** |
| Dimension typing before `Table.Distinct` | Inverted (typed after) | **Fixed (3 / 3 dim tables)** |
| `OrderDateKey` + `UnderlyingDateTimeDataType = Date` | Missing (`'Order Date'`, no annotation) | **Fixed on both Fact & Dim_Date** |
| `Dim_Date` explicit `"en-US"` culture | Missing | **Fixed** |
| Explicit relationship cardinality/direction/active flags | Omitted | **4 / 4 complete** |
| `_Measures` empty 0-row warning | 0 rows | **1 hidden row** |
| `Total Order Items` counts `Order Item Id` | `COUNTROWS(...)` | **`COUNT(Fact_OrderItems[Order Item Id])`** |
| `report.json` visual field bindings checked | 131 | **131 / 131 valid (0 broken)** |
| JSON syntax validation | 5 / 5 valid | **5 / 5 valid** |

---

## 5. Source KPI Baseline Reconciliation (Unfiltered Dataset)

Computed directly from `data/processed/supply_chain_cleaned.csv` (`180,519` rows × `39` cols) matching the exact repaired DAX formulas:

| KPI | Verified Target | Repaired DAX Expression | Source Audit Value | Status |
|---|---:|---|---:|---|
| Gross Sales | `$36,784,735.01` | `SUM(Fact_OrderItems[Sales])` | `$36,784,735.01` | Match (Source) |
| Net Sales | `$33,054,402.38` | `SUM(Fact_OrderItems[Order Item Total])` | `$33,054,402.38` | Match (Source) |
| Total Profit | `$3,966,902.97` | `SUM(Fact_OrderItems[Benefit per order])` | `$3,966,902.97` | Match (Source) |
| Net Profit Margin | `12.00%` | `DIVIDE([Total Profit], [Net Sales], 0)` | `12.00%` | Match (Source) |
| Unique Orders | `65,752` | `DISTINCTCOUNT(Fact_OrderItems[Order Id])` | `65,752` | Match (Source) |
| Order Items | `180,519` | `COUNT(Fact_OrderItems[Order Item Id])` | `180,519` | Match (Source) |
| Total Units | `384,079` | `SUM(Fact_OrderItems[Order Item Quantity])` | `384,079` | Match (Source) |
| Late Delivery Rate (Shipped) | `57.29%` | `DIVIDE([Late Delivery Items], [Shipped Items], 0)` | `57.29%` (`98,977 / 172,765`) | Match (Source) |
| Exact On-Time Delivery Rate (Shipped) | `18.64%` | `DIVIDE([On-Time Items], [Shipped Items], 0)` | `18.64%` (`32,196 / 172,765`) | Match (Source) |
| Advance Delivery Rate (Shipped) | `24.07%` | `DIVIDE([Advance Delivery Items], [Shipped Items], 0)` | `24.07%` (`41,592 / 172,765`) | Match (Source) |
| Average Order Value (Gross) | `$559.45` | `DIVIDE([Gross Sales], [Unique Orders], 0)` | `$559.45` | Match (Source) |
| Average Profit per Order | `$60.33` | `DIVIDE([Total Profit], [Unique Orders], 0)` | `$60.33` | Match (Source) |
| Average Shipping Delay (Shipped) | `+0.565` | `CALCULATE(AVERAGEX(..., real - scheduled), <> "Shipping canceled")` | `+0.565` days | Match (Source) |

*(Live VertiPaq evaluation inside Power BI Desktop requires you to reopen and click **Refresh**.)*

---

## 6. Remaining Manual Verification Checklist (Power BI Desktop UI)

1. **Close** any currently open instance of `Supply_Chain_Analytics.pbip` (do not save the old state over the repaired files).
2. **Reopen** `powerbi/Supply_Chain_Analytics.pbip` in Power BI Desktop.
3. Click **Home → Refresh** and confirm all 6 tables load cleanly (`Fact_OrderItems`: 180,519; `Dim_Date`: 1,127; `Dim_Product`: 118; `Dim_Customer`: 20,652; `Dim_Region`: 23; `_Measures`: 1) with **no warning banners**.
4. Open **Model view** and confirm all 4 relationships show **Many-to-One (`*:1`)**, single-direction arrows, active solid lines, and `Fact_OrderItems[OrderDateKey] → Dim_Date[Date]` both typed as **Date**.
5. Click through all **7 report pages** and verify KPI cards show numeric values matching Section 5, charts render data, and all 5 slicers (`Market`, `Order Region`, `Shipping Mode`, `Customer Segment`, `Order Date`) cross-filter properly.
6. Save via **File → Save** (updates `.pbip`) and optionally **File → Save As → `powerbi/Supply_Chain_Analytics.pbix`**.
