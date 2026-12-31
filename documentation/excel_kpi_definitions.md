# Stage 5: Excel KPI Definitions & Formula Reconciliation

**Workbook:** [excel/Supply_Chain_Analytics.xlsx](../excel/Supply_Chain_Analytics.xlsx)  
**Formula Audit Result (Excel COM `CalculateFullRebuild()`):** **0 errors** across all 7 analytical/dashboard worksheets (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`, `#NULL!`).

---

## 1. Executive Summary KPI Card Formulas & Validation

| KPI Card | Cell | Excel Formula | Stage 3/4 Verified Value | Excel Live Value | Status |
|---|---|---|---:|---:|---|
| **Total Gross Sales** | `A5` | `=SUM(Data!$AC$2:$AC$180520)` | $36,784,735.01 | $36,784,735.01 | **MATCH** |
| **Total Net Sales** | `E5` | `=SUM(Data!$AD$2:$AD$180520)` | $33,054,402.38 | $33,054,402.38 | **MATCH** |
| **Total Profit** | `I5` | `=SUM(Data!$D$2:$D$180520)` | $3,966,902.97 | $3,966,902.97 | **MATCH** |
| **Net Profit Margin** | `M5` | `=I5/E5` | 12.00% | 12.00% | **MATCH** |
| **Unique Orders** | `A9` | `=SUM(Data!$AR$2:$AR$180520)` | 65,752 | 65,752 | **MATCH** |
| **Total Order Items** | `E9` | `=COUNTA(Data!$Z$2:$Z$180520)` | 180,519 | 180,519 | **MATCH** |
| **Total Units Sold** | `I9` | `=SUM(Data!$AB$2:$AB$180520)` | 384,079 | 384,079 | **MATCH** |
| **Late Delivery % (Shipped)** | `M9` | `=COUNTIFS(Data!$E$2:$E$180520,"Late delivery")/COUNTIFS(Data!$AQ$2:$AQ$180520,1)` | 57.29% | 57.29% | **MATCH** |

*(Column mapping notes: `D` = `Benefit per order`, `E` = `Delivery Status`, `Z` = `Order Item Id`, `AB` = `Order Item Quantity`, `AC` = `Sales`, `AD` = `Order Item Total`, `AQ` = `Is Shipped`, `AR` = `Is First Order Line`. Windows Indian-locale formatting displays `$3,67,84,735.01` for `$36,784,735.01`.)*

---

## 2. Helper Columns Added to `Data` (`tbl_SupplyChain`)

| Column | Formula / Logic | Purpose |
|---|---|---|
| `Order Year` | `YEAR(order date)` (`2015–2018`) | Enables fast PivotTable yearly grouping. |
| `Order Month` | `YYYY-MM` (`2015-01`–`2018-01`) | Enables monthly trend slicing. |
| `Delay Days` | `Days for shipping (real) − Days for shipment (scheduled)` | Positive = late; `0` = exact on-time; negative = early. |
| `Is Shipped` | `1` if `Delivery Status ≠ "Shipping canceled"`, else `0` | Clean shipped denominator (`172,765` items) for SLA metrics. |
| `Is First Order Line` | `1` on first occurrence of each `Order Id`, else `0` | Exact `Unique Orders` (`65,752`) via `SUM()` in standard Excel PivotTables. |
| `Is Negative Profit` | `1` if `Benefit per order < 0`, else `0` | Exact loss-making item count (`33,784` = `18.71%`). |

---

## 3. Additional KPI Definitions Used Across Worksheets

- **Avg Order Value (Gross):** `= Gross Sales / Unique Orders` (never row-level mean of `Sales`). Verified: `$559.45` overall (`Consumer $559.68`, `Corporate $562.47`, `Home Office $553.67`).
- **Gross Profit Margin %:** `= Total Profit / Gross Sales` (`10.78%` overall).
- **Late Delivery % (All Items):** `= Late Items / Total Order Items` (`54.83%` overall, includes 7,754 canceled/fraud items).
- **Discount Band Margin:** Evaluated as observed band-level ratios only — correlation/association does **not** prove discounting causes lower profit.
