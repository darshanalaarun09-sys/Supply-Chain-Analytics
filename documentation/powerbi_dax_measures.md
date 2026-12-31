# Stage 6: Power BI DAX Measures Reference

**Semantic Model Table:** `_Measures` (`powerbi/Supply_Chain_Analytics.SemanticModel/definition/tables/_Measures.tmdl`)  
**Total Reusable Measures:** **39** (organized across 6 display folders)  
**Reconciliation Baseline:** Verified against Stages 3 (Python), 4 (SQLite), and 5 (Excel) on the full unfiltered dataset (`180,519` order items, `65,752` unique orders).

---

## 01. Revenue & Profit

| Measure | DAX Expression | Format | Verified Full-Dataset Value |
|---|---|---|---:|
| **`Gross Sales`** | `SUM(Fact_OrderItems[Sales])` | `$#,##0.00` | **$36,784,735.01** |
| **`Net Sales`** | `SUM(Fact_OrderItems[Order Item Total])` | `$#,##0.00` | **$33,054,402.38** |
| **`Total Discount`** | `SUM(Fact_OrderItems[Order Item Discount])` | `$#,##0.00` | **$3,730,378.40** |
| **`Avg Discount Rate`** | `AVERAGE(Fact_OrderItems[Order Item Discount Rate])` | `0.00%` | **10.17%** |
| **`Total Profit`** | `SUM(Fact_OrderItems[Benefit per order])` | `$#,##0.00` | **$3,966,902.97** |
| **`Net Profit Margin`** | `DIVIDE([Total Profit], [Net Sales], 0)` | `0.00%` | **12.00%** |
| **`Gross Profit Margin`** | `DIVIDE([Total Profit], [Gross Sales], 0)` | `0.00%` | **10.78%** |
| **`Realized Gross Sales`** | `CALCULATE([Gross Sales], Fact_OrderItems[Order Status] IN {"COMPLETE", "CLOSED"})` | `$#,##0.00` | **$16,117,939.12** |
| **`Non-Realized Gross Sales`** | `CALCULATE([Gross Sales], Fact_OrderItems[Order Status] IN {"CANCELED", "SUSPECTED_FRAUD"})` | `$#,##0.00` | **$1,570,305.36** |

---

## 02. Volume & Orders (True Order-Level Semantics)

| Measure | DAX Expression | Format | Verified Full-Dataset Value |
|---|---|---|---:|
| **`Unique Orders`** | `DISTINCTCOUNT(Fact_OrderItems[Order Id])` | `#,##0` | **65,752** |
| **`Total Order Items`** | `COUNTROWS(Fact_OrderItems)` *(live TMDL; equivalent to `COUNT(Order Item Id)` on PK table)* | `#,##0` | **180,519** |
| **`Total Units`** | `SUM(Fact_OrderItems[Order Item Quantity])` | `#,##0` | **384,079** |
| **`Unique Customers`** | `DISTINCTCOUNT(Fact_OrderItems[Customer Id])` | `#,##0` | **20,652** |
| **`Average Order Value`** | `DIVIDE([Gross Sales], [Unique Orders], 0)` | `$#,##0.00` | **$559.45** |
| **`Average Order Value (Net)`** | `DIVIDE([Net Sales], [Unique Orders], 0)` | `$#,##0.00` | **$502.71** |
| **`Avg Profit per Order`** | `DIVIDE([Total Profit], [Unique Orders], 0)` | `$#,##0.00` | **$60.33** |
| **`Avg Profit per Item`** | `DIVIDE([Total Profit], [Total Order Items], 0)` | `$#,##0.00` | **$21.97** |

---

## 03. Delivery Performance (Shipped vs. Canceled Separated)

| Measure | DAX Expression | Format | Verified Full-Dataset Value |
|---|---|---|---:|
| **`Shipped Items`** | `CALCULATE([Total Order Items], Fact_OrderItems[Delivery Status] <> "Shipping canceled")` | `#,##0` | **172,765** |
| **`Late Delivery Items`** | `CALCULATE([Total Order Items], Fact_OrderItems[Delivery Status] = "Late delivery")` | `#,##0` | **98,977** |
| **`On-Time Items`** | `CALCULATE([Total Order Items], Fact_OrderItems[Delivery Status] = "Shipping on time")` | `#,##0` | **32,196** |
| **`Advance Delivery Items`** | `CALCULATE([Total Order Items], Fact_OrderItems[Delivery Status] = "Advance shipping")` | `#,##0` | **41,592** |
| **`Canceled Shipping Items`** | `CALCULATE([Total Order Items], Fact_OrderItems[Delivery Status] = "Shipping canceled")` | `#,##0` | **7,754** |
| **`Late Delivery Rate`** | `DIVIDE([Late Delivery Items], [Shipped Items], 0)` | `0.00%` | **57.29%** |
| **`Late Delivery Rate (All)`** | `DIVIDE([Late Delivery Items], [Total Order Items], 0)` | `0.00%` | **54.83%** |
| **`Exact On-Time Delivery Rate`** | `IF([Shipped Items] > 0, DIVIDE(COALESCE([On-Time Items], 0), [Shipped Items], 0), BLANK())` | `0.00%` | **18.64%** *(17.84% all; `0.00%` on `First Class` instead of `(Blank)`)* |
| **`Advance Delivery Rate`** | `IF([Shipped Items] > 0, DIVIDE(COALESCE([Advance Delivery Items], 0), [Shipped Items], 0), BLANK())` | `0.00%` | **24.07%** *(23.04% all; `0.00%` on `First Class` instead of `(Blank)`)* |
| **`On-Time or Early Rate`** | `DIVIDE([On-Time Items] + [Advance Delivery Items], [Shipped Items], 0)` | `0.00%` | **42.71%** *(18.64% + 24.07%)* |
| **`Avg Actual Shipping Days`** | `CALCULATE(AVERAGE(Fact_OrderItems[Days for shipping (real)]), Fact_OrderItems[Delivery Status] <> "Shipping canceled")` | `0.00` | **3.50** (`3.499`) |
| **`Avg Scheduled Shipping Days`** | `AVERAGE(Fact_OrderItems[Days for shipment (scheduled)])` | `0.00` | **2.93** (`2.932`) |
| **`Average Shipping Delay`** | `CALCULATE(AVERAGEX(Fact_OrderItems, Fact_OrderItems[Days for shipping (real)] - Fact_OrderItems[Days for shipment (scheduled)]), Fact_OrderItems[Delivery Status] <> "Shipping canceled")` | `+0.000;-0.000;0.000` | **+0.565** |

---

## 04. Risk & Profitability

| Measure | DAX Expression | Format | Verified Full-Dataset Value |
|---|---|---|---:|
| **`Negative Profit Items`** | `CALCULATE([Total Order Items], Fact_OrderItems[Benefit per order] < 0)` | `#,##0` | **33,784** |
| **`Negative Profit Item %`** | `DIVIDE([Negative Profit Items], [Total Order Items], 0)` | `0.00%` | **18.71%** |

---

## 05. Time Intelligence

| Measure | DAX Expression | Format | Usage Note |
|---|---|---|---|
| **`Gross Sales PY`** | `IF(HASONEVALUE(Dim_Date[Year]), CALCULATE([Gross Sales], SAMEPERIODLASTYEAR(Dim_Date[Date])), BLANK())` | `$#,##0.00` | Guarded to single-year context so unequal multi-year spans are never compared. |
| **`YoY Gross Sales %`** | `IF(HASONEVALUE(Dim_Date[Year]) && NOT ISBLANK([Gross Sales PY]), DIVIDE([Gross Sales] - [Gross Sales PY], [Gross Sales PY]), BLANK())` | `+0.0%;-0.0%;0.0%` | `(Blank)` unfiltered; verified `Jan 2018 vs Jan 2017: -67.8%`; `2016: -0.3%`, `2017: -4.0%`. |
| **`Total Profit PY`** | `IF(HASONEVALUE(Dim_Date[Year]), CALCULATE([Total Profit], SAMEPERIODLASTYEAR(Dim_Date[Date])), BLANK())` | `$#,##0.00` | Guarded to single-year context (`HASONEVALUE(Dim_Date[Year])`). |
| **`YoY Profit %`** | `IF(HASONEVALUE(Dim_Date[Year]) && NOT ISBLANK([Total Profit PY]), DIVIDE([Total Profit] - [Total Profit PY], [Total Profit PY]), BLANK())` | `+0.0%;-0.0%;0.0%` | `(Blank)` unfiltered; verified `2016: -0.7%`, `2017: -0.5%`. |

> **Important:** `2018` only contains **January 2018**. Filter to `Dim_Date[Year Completeness] = "Complete Year"` for annual comparisons, or compare `Jan 2018` specifically against `Jan 2017` (`-67.8%` gross sales, `+21.7%` unique orders).

---

## 06. Top N & Exceptions (Dynamic, Slicer-Aware)

| Measure | DAX Expression | Format | Purpose |
|---|---|---|---|
| **`Top 10 Products Gross Sales`** | `IF(HASONEVALUE(Dim_Product[Product Name]) && NOT ISBLANK([Gross Sales]) && RANKX(ALLSELECTED(Dim_Product[Product Name]), [Gross Sales], , DESC, DENSE) <= 10, [Gross Sales], BLANK())` | `$#,##0.00` | Dynamically ranks Top 10 SKUs by Gross Sales under active slicers. |
| **`Top 10 Products Total Profit`** | `IF(HASONEVALUE(Dim_Product[Product Name]) && NOT ISBLANK([Total Profit]) && RANKX(ALLSELECTED(Dim_Product[Product Name]), [Total Profit], , DESC, DENSE) <= 10, [Total Profit], BLANK())` | `$#,##0.00` | Dynamically ranks Top 10 SKUs by Total Profit under active slicers. |
| **`Loss-Making Products Profit`** | `IF(HASONEVALUE(Dim_Product[Product Name]) && NOT ISBLANK([Total Profit]) && [Total Profit] < 0, [Total Profit], BLANK())` | `$#,##0.00` | Dynamically isolates SKUs with cumulative negative profit (`3` SKUs unfiltered). |
