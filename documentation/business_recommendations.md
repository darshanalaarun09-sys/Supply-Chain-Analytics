# Business Recommendations — Supply Chain Analytics & Optimization

**Evidence Base:** Verified analytical findings from **Stage 3 (Python EDA)**, **Stage 4 (SQLite SQL)**, **Stage 5 (Excel Dashboard)**, and **Stage 6 (Power BI Project — static definitions reconciled; live desktop check pending)**.  
**Dataset Scope:** DataCo SMART Supply Chain (`180,519` order items, `65,752` unique orders, `20,652` customers, `118` SKUs, Jan 2015 – Jan 2018).

> **Analytical Guardrail:** Every finding below cites verified project outputs only. **No projected financial savings, ROI figures, or unverified causal claims are invented.** Observed associations (such as discount bands vs. margins) do not prove causation. Supplier-level, inventory/warehouse, COGS, and return-reason fields do not exist in the DataCo dataset, so recommendations remain strictly within supported operational levers.

---

## Executive Summary of Priority Areas

| Priority Area | Key Verified Signal | Core Focus |
|---|---|---|
| **1. Delivery Performance** | **57.29%** of shipped items arrive late (`+0.565` avg delay days) | Reduce systemic fulfillment delays, starting with highest-volume regions & `Standard Class`. |
| **2. First & Second Class SLAs** | `First Class`: **100.00%** late; `Second Class`: **79.83%** late | Realign promised lead times or separate expedited handling/carrier lanes. |
| **3. Loss-Making Products** | **3 SKUs** net-negative; **18.71%** of items lose money (`-$3.88M`) | Audit pricing, discounts, and upstream cost drivers on loss-making SKUs/items. |
| **4. Customer Retention** | `4+` order customers (**40.76%**) drive **78.25%** of sales | Protect repeat cohorts and evaluate conversion programs for the **43.02%** one-time buyers. |
| **5. High-Revenue Products** | Top **10 of 118** SKUs generate **89.98%** of sales & **89.70%** of profit | Prioritize fulfillment SLA protection & monitoring on core revenue/demand SKUs. |
| **6. Profitability & Ops Monitoring** | **100%** of fraud/canceled on `TRANSFER`; **12.00%** net margin | Separate realized vs. open/non-realized orders; track SLA, margin, and discount caps continuously. |

---

## 1. Improving Overall Delivery Performance

- **Verified Business Finding:**
  - Across **172,765** non-canceled shipped order items (`180,519` total; `7,754` canceled shipping excluded), **98,977 (57.29%)** arrived late, **32,196 (18.64%)** arrived exactly on time, and **41,592 (24.07%)** arrived early (**42.71%** combined on-time or early). Order-level shipped late rate is **57.31%**.
  - Late rates remained chronically elevated across every complete year (**57.33%** in 2015, **57.48%** in 2016, **56.96%** in 2017; **58.66%** in partial Jan 2018) and every calendar month (**56.70%–58.01%** shipped).
  - High-volume **Standard Class** (`59.69%` of volume) produces **41,023 late items** (**41.4%** of all late items) despite having the lowest late rate (**39.77%** shipped).
  - Regionally, **Central Africa** records the highest shipped late rate (**60.15%**, `+0.640` avg delay days), while **Western Europe** (**$5.89M** sales, **58.53%** late) and **Central America** (**$5.67M** sales, **57.11%** late) represent the largest revenue exposure. **Canada** records the lowest late rate (**51.60%** shipped, `+0.391` avg delay days).
- **Business Problem:** Chronic SLA misses affect more than half of shipped orders year-round, indicating a systemic fulfillment or scheduling gap rather than isolated seasonal spikes.
- **Recommended Action:**
  - Conduct an end-to-end review of pick/pack cutoff times, carrier handoffs, and promised transit windows.
  - Launch targeted SLA improvement pilots first on **`Standard Class`** and high-revenue regions (**`Western Europe`** and **`Central America`**) where operational improvements affect the largest order volume.
  - Benchmark logistics practices from **`Canada`** (`51.60%` late) against high-delay regions (**`Central Africa`**, **`Western Europe`**, **`South Asia`**).
- **Expected Business Benefit:** More reliable order fulfillment, fewer missed delivery promises, improved customer experience, and reduced customer-service escalations over time.
- **KPIs Management Should Monitor:**
  - `Late Delivery Rate` (Shipped, excluding `Shipping canceled`)
  - `On-Time or Early Rate` (Shipped) alongside `Exact On-Time Delivery Rate` and `Advance Delivery Rate`
  - `Average Shipping Delay` (Actual − Scheduled days, shipped)
  - Late items count by `Shipping Mode` and `Order Region`

---

## 2. Investigating First Class and Second Class Late Deliveries

- **Verified Business Finding:**
  - **`First Class`** (`27,814` total items; `26,513` shipped): **100.00%** shipped late (**0** exact on-time, **0** early). Scheduled duration is **1.00 day**, while actual duration is **2.00 days** on every shipped record (mean delay **`+1.000` day**).
  - **`Second Class`** (`35,216` total items; `33,806` shipped): **79.83%** shipped late (**76.63%** of all items). Scheduled duration is **2.00 days**, while actual duration averages **3.993 days** (mean delay **`+1.993` days**) — virtually identical to **`Standard Class`** (**3.994 actual days** shipped).
  - **`Same Day`** (`9,737` total items; `9,293` shipped): **47.93%** shipped late (**0.479 actual days** vs. `0.00` scheduled).
- **Business Problem:** Expedited shipping tiers consistently fail to meet their advertised lead times — `First Class` never achieved 1-day delivery across the entire 3-year record, and `Second Class` moves at `Standard Class` speed while promising half the duration.
- **Recommended Action:**
  - Audit carrier routing and fulfillment-center dispatch priority to verify whether `First Class` and `Second Class` orders are physically segregated from `Standard Class` freight.
  - Immediately align customer-facing delivery promises with realistic historical capability (e.g., resetting `First Class` expectations from 1 day to 2 days, and reviewing `Second Class` 2-day vs. 4-day SLAs) unless faster carrier/cutoff lanes are introduced.
  - Review `Same Day` order cutoff rules to evaluate why nearly half ship the next calendar day.
- **Expected Business Benefit:** Restores credibility of expedited shipping promises, lowers customer disappointment and refund/re-ship exposure on premium tiers, and clarifies whether expedited tier pricing reflects actual service differentiation.
- **KPIs Management Should Monitor:**
  - `Late Delivery Rate` (Shipped) by `Shipping Mode`
  - `Avg Actual Shipping Days` (Shipped) vs. `Avg Scheduled Shipping Days` by `Shipping Mode`
  - `Average Shipping Delay` (Days) by `Shipping Mode`
  - `Exact On-Time Delivery Rate` by `Shipping Mode`

---

## 3. Reviewing Loss-Making Products & Negative-Profit Line Items

- **Verified Business Finding:**
  - **0 of 50 categories** are cumulatively unprofitable, but **3 of 118 products** ended with negative cumulative profit:
    1. **`SOLE E35 Elliptical`** (`Strength Training`): **`-$965.12`** across `15` items (`-3.65%` net margin; `20.00%` loss-making items).
    2. **`Bushnell Pro X7 Jolt Slope Rangefinder`** (`Kids' Golf Clubs`): **`-$255.95`** across `11` items (`-4.22%` net margin; `27.27%` loss-making items).
    3. **`SOLE E25 Elliptical`** (`Basketball`): **`-$169.56`** across `10` items (`-1.80%` net margin; `30.00%` loss-making items).
  - Across the entire dataset, **33,784 order items (`18.71%`)** and **13,909 unique orders (`21.15%`)** recorded negative profit (`Benefit per order < 0`), totaling **`-$3,883,547.35`** in losses against **`$3,966,902.97`** net portfolio profit. These loss-making items are spread evenly across every market (`18.58%–18.92%`), customer segment (`18.60%–18.85%`), and order status (`18.37%–19.84%`).
- **Business Problem:** Systemic line-item losses nearly equal total net profit, and three high-ticket, low-volume SKUs (`$599.99–$1,999.99`) generated cumulative net losses.
- **Recommended Action:**
  - Audit pricing, discount floors, and freight/handling surcharges for `SOLE E35 Elliptical`, `SOLE E25 Elliptical`, and `Bushnell Pro X7 Jolt Slope Rangefinder` (as well as thin-margin `Strength Training` at **`0.68%`** net margin) before running promotions on them.
  - Integrate upstream cost-of-goods-sold (COGS), freight-cost, and return-reason data into future analytics stages to isolate why nearly 1 in 5 line items loses money across every segment and market.
  - Run controlled discount-cap tests rather than assuming discounts alone cause negative profit (row-level discount vs. profit-ratio correlation is near zero: Pearson `r = -0.0027`, Spearman `ρ = -0.0018`, though aggregate gross margin shifts from `13.09%` at `0%` discount to `9.03%` at `20.01%–25%`).
- **Expected Business Benefit:** Better visibility into margin leakage, improved pricing discipline on high-ticket/low-volume SKUs, and stronger foundation for protecting net margin once cost data is integrated.
- **KPIs Management Should Monitor:**
  - `Negative Profit Items` and `Negative Profit Item %`
  - `Total Profit` and `Net Profit Margin` by `Product Name` and `Category Name`
  - Count of SKUs with cumulative `Total Profit < 0`
  - `Net Profit Margin` and `Gross Profit Margin` by `Discount Band`

---

## 4. Improving Customer Retention & Repeat Order Growth

- **Verified Business Finding:**
  - From Stage 4 SQL cohort analysis (`20,652` unique customers):
    - **High-Frequency (`7+` orders):** `2,253` customers (`10.91%`) generate **`$10.81M`** in gross sales (**`$4,796.85`/customer**, avg lifespan `778.7` days) and **`$1.20M`** in profit.
    - **Frequent (`4–6` orders):** `6,164` customers (`29.85%`) generate **`$17.98M`** in gross sales (**`$2,916.39`/customer**, avg lifespan `660.2` days) and **`$1.88M`** in profit.
    - Combined **`4+` order customers (`40.76%`)** generate **`$28.78M` (`78.25%` of gross sales)**.
    - **One-Time (`1` order):** `8,884` customers (`43.02%`) contribute **`$2.79M` (`7.60%` of sales; `$314.57`/customer)**.
  - Across segments (`Consumer`: `51.91%` sales, `Corporate`: `30.36%`, `Home Office`: `17.73%`), AOV (**`$553.67–$562.47`**), net margin (**`11.79%–12.08%`**), and shipped late delivery rates (**`57.08%–57.59%`**) are nearly identical.
- **Business Problem:** A large base of one-time customers (`43.02%`) generates only `7.60%` of sales, while high-value repeat and `Corporate` accounts (`$11.17M` sales) receive no measurable delivery-reliability advantage over single-order or consumer accounts.
- **Recommended Action:**
  - Prioritize SLA reliability and proactive delay communication for `4+` order repeat customers and `Corporate` accounts to protect the core revenue base.
  - Design targeted second-order onboarding and retention follow-ups for `One-Time` (`1` order) and `Repeat (2–3 orders)` buyers (taking care to separate impacts of the late-2017 catalog shift).
  - Evaluate whether differentiated B2B service tiers for `Corporate` buyers are commercially viable.
- **Expected Business Benefit:** Higher protection of core repeat-customer revenue, clearer retention focus toward converting one-time buyers, and improved competitive positioning for B2B accounts.
- **KPIs Management Should Monitor:**
  - `Unique Customers` and `Unique Orders` by frequency cohort (`1`, `2–3`, `4–6`, `7+`)
  - Share of `Gross Sales` and `Total Profit` from repeat (`4+` orders) vs. one-time buyers
  - `Average Order Value` (order-level `Gross Sales / Unique Orders`) and `Avg Profit per Order` by `Customer Segment`
  - `Late Delivery Rate` (Shipped) by `Customer Segment`

---

## 5. Managing High-Revenue & High-Demand Core Products

- **Verified Business Finding:**
  - Out of **118 SKUs**, the **top 10 products (`8.47%` of catalog)** generate **`$33.10M` (`89.98%` of gross sales)** and **`$3.56M` (`89.70%` of total profit)**. The top 8 alone account for **`84.72%`** of sales and **`84.76%`** of profit.
  - Top revenue & profit SKU: **`Field & Stream Sportsman 16 Gun Fire Safe`** (**`$6.93M`** sales, **`$756.2K`** profit, `17,325` units).
  - Top unit-demand SKU: **`Perfect Fitness Perfect Rip Deck`** (**`73,698`** units, **`$4.42M`** sales, **`$493.8K`** profit).
  - By contrast, the **bottom 10 products** generate only **`$3,059.59–$8,399.72`** each in cumulative sales.
- **Business Problem:** Extreme Pareto concentration means operational disruptions, SLA failures, or pricing misconfigurations on just 10 SKUs put nearly 90% of revenue and profit at risk, while long-tail SKUs add catalog complexity with minimal revenue contribution.
- **Recommended Action:**
  - Assign dedicated executive and fulfillment monitoring to the **Top 10 SKUs** by sales, profit, and unit demand (including `Late Delivery Rate`, margin tracking, and alert thresholds for negative-profit spikes).
  - Conduct a periodic portfolio rationalization review on low-volume tail SKUs (bottom 10) to assess whether they remain strategically necessary (e.g., cross-selling or recent Oct 2017–Jan 2018 catalog additions) versus candidates for simplification.
  - Track the dual **`Category Id`** mapping for **`Electronics`** (`Footwear` ID `13` vs. `Outdoors` ID `37`) separately so reporting never mixes distinct department-scoped product lines.
- **Expected Business Benefit:** Reduced revenue-concentration risk through tighter operational oversight on flagship SKUs, and cleaner catalog governance across low-volume items.
- **KPIs Management Should Monitor:**
  - Top 10 SKU share of `Gross Sales` and `Total Profit`
  - `Late Delivery Rate` (Shipped) on Top 10 SKUs
  - `Net Profit Margin` and `Negative Profit Item %` on Top 10 SKUs
  - Unit demand (`Total Units`) and `Gross Sales` trend for bottom-tier/new-department SKUs

---

## 6. Monitoring Profitability, Payment Risk & Operational Performance

- **Verified Business Finding:**
  - **Order-status realization gap:** Out of **`$36.78M`** headline gross sales, **`$16.12M` (`43.8%`)** is finalized (`COMPLETE`/`CLOSED`), **`$1.57M` (`4.27%`; `2,855` unique orders)** is non-realized (`CANCELED`/`SUSPECTED_FRAUD`), and the remainder is open/in-progress (`PENDING`, `PENDING_PAYMENT`, `PROCESSING`, `ON_HOLD`, `PAYMENT_REVIEW`).
  - **Payment-type risk concentration:** **100.00%** of **`SUSPECTED_FRAUD`** (`4,062` items, `8.14%` of `TRANSFER` volume) and **100.00%** of **`CANCELED`** (`3,692` items, `7.40%` of `TRANSFER` volume) occur on **`TRANSFER`** payments — a **`15.54%` combined non-realization rate**. `DEBIT`, `PAYMENT`, and `CASH` each record **`0.00%`**.
  - **Time-series & reporting caveats:** Full-year gross sales moved from **`$12.34M`** (2015) and **`$12.30M`** (2016) to **`$11.81M`** (2017, **`-4.03% YoY`**) while unique orders rose (**`+4.83%`** to `21,866`). **Oct 2017 – Jan 2018** reflects a sharp catalog shift (`2017-09` `$1.14M` / AOV `$663.83` → `2018-01` `$331.7K` / AOV `$156.22`). `2018` is **partial-year (January only)**, and Markets show **rolling monthly coverage** in the dataset.
- **Business Problem:** Reviewing headline totals without separating order status, payment risk, partial-year periods, and rolling regional coverage can obscure revenue quality and misguide leadership decisions.
- **Recommended Action:**
  - Standardize management reporting in Excel and Power BI to track **Realized** (`COMPLETE`/`CLOSED`), **Open**, and **Non-Realized** (`CANCELED`/`SUSPECTED_FRAUD`) revenue side-by-side.
  - Review verification and fraud-screening workflows specifically on **`TRANSFER`** payments (`15.54%` combined fraud/cancellation rate).
  - Always label **`2018-01`** as partial-year data, compare complete years (`2015–2017`) or apples-to-apples months (`Jan 2015–2018`), and disclose rolling Market coverage when interpreting monthly regional trends.
  - Maintain consistent KPI definitions across Python, SQL, Excel, and Power BI — specifically separating `Exact On-Time Delivery Rate` (`18.64%`), `Advance Delivery Rate` (`24.07%`), and `On-Time or Early Rate` (`42.71%`).
- **Expected Business Benefit:** More accurate executive decision-making based on realized revenue, focused risk monitoring on the sole payment method showing fraud/cancellation exposure, and reliable cross-tool KPI governance.
- **KPIs Management Should Monitor:**
  - `Realized Gross Sales` vs. `Non-Realized Gross Sales`
  - `SUSPECTED_FRAUD %` and `CANCELED %` by payment `Type`
  - `Gross Sales`, `Net Sales`, `Total Profit`, and `Net Profit Margin` (all statuses & realized-only)
  - `YoY Gross Sales %`, `YoY Profit %`, and `Average Order Value` (complete years / apples-to-apples months only)

---

## Implementation Horizon & Data Gaps to Address Next

| Horizon | Focus Areas |
|---|---|
| **Immediate (0–30 days)** | Align `First Class` / `Second Class` advertised SLAs with verified transit reality; add `Order Status` & `TRANSFER` risk monitoring; complete live Power BI Desktop verification checklist (`documentation/stage6_kpi_reconciliation.md`). |
| **Near-Term (30–90 days)** | Launch `Standard Class` SLA improvement pilots in `Western Europe` & `Central America`; audit the 3 negative-profit SKUs; implement repeat-customer / `Corporate` SLA tracking and controlled discount-cap tests. |
| **Ongoing / Future Data** | Integrate verified **supplier**, **warehouse/inventory**, **COGS**, and **return-reason** datasets to unlock root-cause margin recovery, vendor scorecards, and stock optimization (not supported by DataCo alone). |
