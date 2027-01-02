# Supply Chain Analytics & Optimization — Case Study

![Executive Overview — Power BI Desktop](images/powerbi_screenshots/executive_overview.png)

## Problem

An e-commerce business needs to know why deliveries arrive late, which products and regions drive profit, and where money or orders are being lost. Using three years of historical order data, this project turns raw transaction records into clear delivery, product, profitability, and risk reports.

## Data

- **Source:** Public **DataCo SMART Supply Chain Dataset** (Constante, Silva, & Pereira, 2019, Mendeley Data, CC BY 4.0).
- **Size:** `180,519` order line items, `65,752` unique orders, `20,652` customers, and `118` products (`384,079` total units).
- **Date range:** `2015-01-01` to `2018-01-31` *(note: **2018 includes January only**)*.
- **Key totals:** `$36,784,735.01` gross sales · `$33,054,402.38` net sales (after discounts) · `$3,966,902.97` profit (`12.00%` net profit margin).
- **Raw file note:** The original CSV (`180,519 × 53`, `cp1252` encoding) is kept unchanged locally and excluded from Git.

## Approach

1. **Clean & protect privacy (Python):** Decoded the raw file with `cp1252`, exported UTF-8, dropped 5 personal identifier/credential columns plus 9 duplicate or non-informative columns, and kept all `180,519` rows (`39` columns, zero new missing values).
2. **Explore patterns (Python):** Checked delivery rates, shipping modes, regions, products, discounts, customer segments, and monthly trends.
3. **Verify in a database (SQLite SQL):** Loaded all `180,519` rows into `supply_chain.db`, added 11 indexes, and ran 39 SQL queries to cross-check the Python metrics.
4. **Build dashboards (Excel, Power BI, Web):** Created an 8-sheet Excel workbook, a 7-page Power BI dashboard (`39` DAX measures, Dropdown slicers), and a GitHub Pages web demo built from pre-aggregated, zero-PII JSON data.

### Check of the 57.29% Late Delivery Figure

Verified directly from `data/processed/supply_chain.db`:

- **57.29%** covers **non-canceled, shipped order line items** — `98,977` late items ÷ `172,765` shipped items (`57.2900%`).
- It **excludes** `7,754` line items marked `Shipping canceled` (`3,692` `CANCELED` + `4,062` `SUSPECTED_FRAUD`).
- If all `180,519` line items are included, the late rate is **54.83%**.
- At the **distinct order level** (excluding `2,855` canceled/suspected-fraud orders), `36,048` ÷ `62,897` shipped orders arrived late (**57.31%**).

## Key Findings

1. **Over half of shipped items arrive late, especially on faster tiers.**  
   Across `172,765` shipped items, **57.29%** were late (`18.64%` arrived exactly on time, `24.07%` arrived early). **`First Class`** (`26,513` shipped items) was **100.00% late** (every shipped item took `2.00` days vs. `1.00` day scheduled). The uniform result may reflect how the dataset records shipping days. **`Second Class`** (`33,806` shipped items) was **79.83% late** (averaging `3.993` days vs. `2.00` scheduled — almost identical to `Standard Class` at `3.994` days). By volume, **`Standard Class`** still accounted for the most late items (**`41,023`** of `98,977`, at a `39.77%` late rate).

2. **Almost 90% of sales and profit come from 10 products, while nearly 1 in 5 items loses money.**  
   The top **10 of 118 products** generated **`$33.10M` (`89.98%`)** of gross sales and **`$3.56M` (`89.70%`)** of total profit. Three products had negative total profit (`SOLE E35 Elliptical`: `-$965.12`, `Bushnell Pro X7 Jolt Slope Rangefinder`: `-$255.95`, `SOLE E25 Elliptical`: `-$169.56`). Across the whole dataset, **`33,784` line items (`18.71%`)** had negative profit totaling **`-$3,883,547.35`**.

3. **All canceled and suspected-fraud items use `TRANSFER` payments.**  
   Every single `SUSPECTED_FRAUD` item (**`4,062`**) and `CANCELED` item (**`3,692`**) occurred on **`TRANSFER`** (`49,883` total items). `DEBIT` (`69,295`), `PAYMENT` (`41,725`), and `CASH` (`19,616`) had **`0`** canceled and **`0`** suspected-fraud items. This may be a rule built into the dataset, so check it before acting on it.

## Recommendations

These are suggestions that have not been tested.

- **Fix shipping promises and review dispatch lanes:** Match `First Class` (`1` day promised vs. `2` actual) and `Second Class` (`2` days promised vs. `3.99` actual) promises to real delivery times, or verify why expedited tiers are not faster than `Standard Class`.
- **Target high-volume delays first:** Focus SLA tracking on `Standard Class` (`41,023` late items) and top-volume markets/regions, and compare practices against lower-delay regions such as `Canada` (`51.60%` late shipped, per `documentation/eda_business_insights.md`).
- **Protect top SKUs and audit loss-making items:** Monitor fulfillment and pricing for the top 10 products (`89.98%` of sales). Review pricing, discounts, and cost data for the 3 net-negative SKUs and the `33,784` negative-profit items.
- **Review `TRANSFER` payment checks & separate order status in reports:** Inspect fraud/cancellation review steps on `TRANSFER` orders, and report completed/closed orders separately from open, canceled, or suspected-fraud orders.

## Limitations

- **Missing operational fields:** No supplier IDs, inventory levels, warehouse IDs, unit COGS, freight costs, or return reasons exist in DataCo.
- **Partial year 2018:** Only **January 2018** is present (`2,123` orders), so full-year comparisons must use `2015–2017` only (or Jan 2018 vs. Jan 2017).
- **Upstream artifacts & patterns:** `Order Zipcode` is mostly blank; zip codes under 10,000 lack leading zeros; some city/state names contain `?`; `2017-10` to `2018-01` shows a product-mix shift (orders rose while sales fell); and individual Markets appear only in subsets of months.
- **No proof of cause:** Patterns (such as discounts vs. profit margins) show association only, not causation.
- **Public dataset:** the real company is unknown, no business impact has been measured, and the causes of delays and losses are unknown.

## Tools

- **Python 3.12:** `Pandas`, `NumPy`, `Matplotlib`, `Seaborn`, `Jupyter`, `OpenPyXL`
- **SQL:** `SQLite 3` (indexed database, 39 analytical & validation queries)
- **Excel:** PivotTables, PivotChart, Tables, Slicers, PowerShell COM build
- **Power BI Desktop:** `PBIP` / `TMDL` / `PBIR`, Star Schema, `39` DAX measures, `7` pages
- **Web Live Demo:** HTML, CSS, JavaScript, `Chart.js`, GitHub Pages
