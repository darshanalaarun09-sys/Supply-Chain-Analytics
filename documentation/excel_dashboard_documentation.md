# Stage 5: Excel Dashboard Documentation

**Workbook Path:** [excel/Supply_Chain_Analytics.xlsx](../excel/Supply_Chain_Analytics.xlsx)  
**Build Scripts:** [scripts/build_excel_workbook.py](../scripts/build_excel_workbook.py) (layout, tables, formulas, conditional formatting, data validation, charts) + [scripts/enhance_excel_com.ps1](../scripts/enhance_excel_com.ps1) (native Excel bulk import of 180,519 rows, PivotTable, PivotChart, 4 interactive slicers, full formula recalculation & error audit).  
**Source Data:** `data/processed/supply_chain_cleaned.csv` *(read-only, SHA-256 unchanged: `1f84b041ca2600fc...06f172a`)* and Stage 4 verified SQL CSV exports.

---

## 1. Worksheets Overview (8 Total)

| # | Worksheet | Contents & Key Visuals |
|---:|---|---|
| 1 | **`Executive Summary`** | Corporate dashboard with **8 formula-driven KPI cards**, **3 Data Validation filter dropdowns** (`SUMIFS`/`COUNTIFS`), **4 executive charts**, **Key Insights & Limitations strip**, **1 live PivotTable (`pt_ExecMarketSummary`)**, **1 PivotChart (`ch_ExecPivot`)**, and **4 interactive Slicers** (`Market`, `Order Region`, `Shipping Mode`, `Customer Segment`). |
| 2 | **`Delivery Analysis`** | Live formula tables for Delivery Status & Shipping Mode performance, all 23 Order Regions (Red/Yellow/Green conditional scale), 37-month delivery trend, and 4 native Excel charts. |
| 3 | **`Regional Analysis`** | Live formula Market summary table, all 23 Order Regions with conditional formatting on Net Margin % & Late %, and 3 native Excel charts. |
| 4 | **`Product Analysis`** | Top 10 SKUs by Sales, Top 10 SKUs by Profit, Bottom 10 SKUs by Sales, **all 3 loss-making SKUs** (flagged red), full 51 Category–Department rows, and 4 native Excel charts. |
| 5 | **`Profitability Analysis`** | Order-status revenue realization (`Finalized` / `Open` / `Canceled & Fraud`), 6 Discount Bands (gross & net margin), Payment-Type Fraud/Cancellation audit (`100%` on `TRANSFER`), and 2 native Excel charts. |
| 6 | **`Customer Segmentation`** | Live formula summary for `Consumer`, `Corporate`, `Home Office` (true order-level AOV), Repeat Customer Frequency Cohorts (`1`, `2–3`, `4–6`, `7+`), Segment × Shipping Mode matrix, and 3 native Excel charts. |
| 7 | **`Monthly Trends`** | Complete-year comparison (`2015–2017` with YoY `%` formulas; `2018` highlighted amber as **Jan-only partial year**), apples-to-apples January 2015–2018 comparison, full 37-month table, and 4 native Excel charts. |
| 8 | **`Data`** | Full **180,519 order-item records × 45 columns** (39 clean Stage 2 columns + 6 PivotTable helper columns) formatted as named Excel Table **`tbl_SupplyChain`** (`$A$1:$AS$180520`). Zero PII columns. |

---

## 2. Interactive Controls & Excel Features Implemented

- **Real Named Excel Tables:** `tbl_SupplyChain` (180,519 rows) plus structured Excel Tables on every analytical worksheet (`tbl_DeliveryStatus`, `tbl_ShippingModes`, `tbl_DeliveryRegions`, `tbl_DeliveryMonthly`, `tbl_Markets`, `tbl_Regions`, `tbl_Top10Sales`, `tbl_Top10Profit`, `tbl_Bottom10Sales`, `tbl_LossProducts`, `tbl_Categories`, `tbl_Realization`, `tbl_DiscountBands`, `tbl_PaymentFraud`, `tbl_Segments`, `tbl_Cohorts`, `tbl_SegmentMode`, `tbl_Yearly`, `tbl_JanYoY`, `tbl_MonthlyTrends`).
- **Live PivotTable & PivotChart:** `pt_ExecMarketSummary` (rows: `Market`; values: `Gross Sales`, `Total Profit`, `Unique Orders` via `SUM(Is First Order Line)`, `Order Items`) paired with `ch_ExecPivot`.
- **4 Real Interactive Excel Slicers:** Connected to `pt_ExecMarketSummary` — **`Market`**, **`Order Region`**, **`Shipping Mode`**, and **`Customer Segment`**.
- **Data Validation Filter Panel:** Dropdowns on `Executive Summary` (`B13`, `E13`, `H13`) driving live `SUMIFS` / `COUNTIFS` metrics (`Filtered Sales`, `Filtered Profit`, `Filtered Orders`, `Filtered Late %`).
- **Conditional Formatting:** Color scales on regional margin & late-delivery columns; red highlight rules on negative-profit SKUs and `TRANSFER` fraud rate.
- **Formatting & Print Setup:** Corporate Navy/Blue/Teal/Slate palette, Calibri typography, hidden gridlines on dashboard sheets, frozen header on `Data`, landscape fit-to-page print configuration.

---

## 3. Data Accuracy & Known Limitations

- **Unique Orders vs. Order Items:** Because `Data` stores 1 row per `Order Item Id`, the helper column **`Is First Order Line`** (`1` on first occurrence of each `Order Id`, `0` otherwise) enables exact **`Unique Orders` = `65,752`** via `SUM()` in both standard formulas and PivotTables without double-counting. *(Note: when filtering inside a PivotTable using **non-order-level** dimensions, every `Order Id` in this dataset consistently shares one `Market`, `Order Region`, `Shipping Mode`, and `Customer Segment`, so slicer-filtered `SUM(Is First Order Line)` stays exact.)*
- **Locale Number Formatting:** On Windows systems using Indian regional settings, `$#,##0.00` displays grouping separators as `$3,67,84,735.01` (`$36,784,735.01` US format). Underlying numeric values match Stages 3 & 4 identically.
- **Partial-Year & Coverage Caveats:** `2018` contains **January 2018 only**; Markets appear in rolling subsets of calendar months; Oct 2017–Jan 2018 reflects a catalog shift toward lower-priced single-item departments.
- **Out-of-Scope Data:** Supplier-level and actual inventory-level fields do not exist in the DataCo dataset and are not fabricated.
