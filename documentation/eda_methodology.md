# Stage 3: EDA Methodology & KPI Definitions

**Project:** Supply Chain Analytics & Optimization  
**Input Dataset:** `data/processed/supply_chain_cleaned.csv` *(read-only, unmodified)*  
**Input SHA-256 (Verified Pre & Post):** `1f84b041ca2600fc7aff6a4d9dce4d48369aa6dd35718c494f4c87e6906f172a`  
**Script:** [scripts/eda_analysis.py](../scripts/eda_analysis.py)  
**Executed Notebook:** [notebooks/02_exploratory_data_analysis.ipynb](../notebooks/02_exploratory_data_analysis.ipynb)

---

## 1. Granularity & Double-Counting Safeguards

| Entity | Column / Formula | Verified Count | Usage Rule |
|---|---|---:|---|
| **Order Line Item** | Row count / `Order Item Id.nunique()` | **180,519** | One row represents one line item, **not** one customer order. |
| **Unique Customer Order** | `Order Id.nunique()` | **65,752** | Always count orders via `nunique()`, never `count()`. |
| **Unique Customer** | `Customer Id.nunique()` | **20,652** | Average items/order = `180,519 / 65,752 = 2.75`. |
| **Unique Products** | `Product Card Id.nunique()` | **118** | Spans 50 categories across 11 departments. |
| **Geography** | `Market` / `Order Region` / `Order Country` | `5` / `23` / `164` | Order destinations across Jan 2015 – Jan 2018. |

**Profit & Sales Double-Counting Check:** Stage 2 verified that `Sales` (gross line-item sales before discount), `Order Item Total` (net line-item sales after discount), and `Benefit per order` (line-item profit, exact duplicate of `Order Profit Per Order`) are stored **at the line-item level**. Summing across rows yields exact portfolio totals with zero double-counting.

---

## 2. KPI Formula Definitions

| KPI | Exact Formula | Notes |
|---|---|---|
| **Gross Sales** | $\sum \text{Sales}$ | Line-item revenue before discounts. |
| **Net Sales (After Discount)** | $\sum \text{Order Item Total}$ | Line-item revenue after discounts (`Sales - Order Item Discount`). |
| **Total Profit** | $\sum \text{Benefit per order}$ | Sum of line-item profit across analyzed scope. |
| **Profit Margin on Net Sales (%)** | $\frac{\sum \text{Benefit per order}}{\sum \text{Order Item Total}} \times 100$ | Primary margin KPI used in this project. |
| **Profit Margin on Gross Sales (%)** | $\frac{\sum \text{Benefit per order}}{\sum \text{Sales}} \times 100$ | Reported alongside net margin for transparency. |
| **Avg Profit per Order Item** | $\frac{\sum \text{Benefit per order}}{N_{\text{items}}}$ | Row-level average across line items. |
| **Avg Order Value (Gross)** | $\frac{\sum \text{Sales}}{\text{nunique}(\text{Order Id})}$ | True order-level AOV (never row-level mean). |
| **Avg Order Profit** | $\frac{\sum \text{Benefit per order}}{\text{nunique}(\text{Order Id})}$ | True order-level profit per customer order. |
| **Shipping Delay (Days)** | $\text{Days for shipping (real)} - \text{Days for shipment (scheduled)}$ | Positive = late; `0` = on time; negative = early. |
| **Late Delivery % (All Items)** | $\frac{\#(\text{Late delivery})}{N_{\text{all items}}} \times 100$ | Includes canceled/suspected-fraud orders in denominator. |
| **Late Delivery % (Shipped)** | $\frac{\#(\text{Late delivery})}{N_{\text{non-canceled shipped}}} \times 100$ | Excludes `Shipping canceled` (`7,754` items); primary operational SLA metric. |
| **On-Time or Early % (Shipped)** | $\frac{\#(\text{Shipping on time}) + \#(\text{Advance shipping})}{N_{\text{non-canceled shipped}}} \times 100$ | Distinguishes exact on-time from early arrivals. |
| **Negative-Profit Item %** | $\frac{\#(\text{Benefit per order} < 0)}{N_{\text{items}}} \times 100$ | Tracks share of loss-making order line items. |

---

## 3. Critical Analytical Context & Limitations

1. **Order-Level vs. Row-Level Delivery Consistency:** Verified **0** orders have conflicting `Delivery Status` values across their line items. Consequently, row-level late rate (54.83% all / 57.29% shipped) and order-level late rate (54.82% all / 57.31% shipped) agree closely.
2. **Realized vs. Non-Realized Orders:** Reported headline sales/profit cover **all** 180,519 line items (`$36.78M` gross sales; `$3.97M` profit). However, `CANCELED` + `SUSPECTED_FRAUD` represent **2,855 unique orders** (**7,754 items**, **$1.57M** gross sales, **$160.5K** book profit), and only `COMPLETE` + `CLOSED` (**28,965 orders**, **$16.12M** gross sales, **$1.78M** profit) represent finalized transactions. Both views are reported explicitly in `profitability_analysis.csv`.
3. **Rolling Regional Coverage Artifact:** Heatmap analysis revealed that each `Market` only appears in specific calendar months (e.g., `LATAM` in Jan–Jun; `Pacific Asia` in Jan–Apr & Jul–Dec; `Europe` in Jan & May–Dec; `USCA` in Jan & Apr–Dec; `Africa` in Jan & Sep–Dec). Therefore, **Market × Month** differences should **not** be interpreted as natural seasonal demand drops without recognizing this dataset design.
4. **Oct 2017 – Jan 2018 Catalog/Volume Shift & Partial Year:** `2018` contains **January 2018 only** (1 month), so YoY comparisons strictly compare complete 12-month years (**2015–2017**). Between Oct 2017 and Jan 2018, the catalog shifted dramatically toward new single-item departments (`Discs Shop`, `Book Shop`, `Health and Beauty`, `Technology`), driving unique orders **up** (~2,100/mo) while gross sales dropped ~70%.
5. **Correlation ≠ Causation:** Pearson and Spearman coefficients measure linear/monotonic statistical association only and do **not** establish causal impact.
6. **Out-of-Scope Areas:** Supplier-level performance and actual inventory/warehouse stock optimization remain out of scope because those fields do not exist in the DataCo dataset.

---

## 4. Exported Stage 3 Deliverables

| Deliverable | Path |
|---|---|
| Reproducible EDA Script | `scripts/eda_analysis.py` |
| Executed Notebook | `notebooks/02_exploratory_data_analysis.ipynb` |
| Delivery Analysis CSV | `data/reports/delivery_analysis.csv` |
| Regional Analysis CSV | `data/reports/regional_analysis.csv` |
| Product Analysis CSV | `data/reports/product_analysis.csv` |
| Profitability Analysis CSV | `data/reports/profitability_analysis.csv` |
| Customer Segment CSV | `data/reports/customer_segment_analysis.csv` |
| Monthly Trends CSV | `data/reports/monthly_trends.csv` |
| Visualizations (11 PNGs) | `images/stage3/01_*.png` through `11_*.png` |
