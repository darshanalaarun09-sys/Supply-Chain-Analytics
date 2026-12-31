# Stage 3: Exploratory Data Analysis — Business Insights & Recommendations

**Project:** Supply Chain Analytics & Optimization  
**Dataset:** `data/processed/supply_chain_cleaned.csv` (`180,519` order items, `65,752` unique orders, `20,652` customers, Jan 2015 – Jan 2018)  
**Supporting Reports:** `data/reports/*.csv` | **Charts:** `images/stage3/*.png`

> **Analytical Guardrail:** Every statistic below is computed directly from the cleaned DataCo dataset. Observed correlations indicate statistical associations only and do **not** prove causation. Supplier-level and inventory-level recommendations are excluded because those fields are absent from this dataset.

---

## Executive KPI Snapshot

| KPI | Value | Denominator / Definition |
|---|---|---|
| **Order Line Items** | **180,519** | Unique `Order Item Id` rows |
| **Unique Customer Orders** | **65,752** | `Order Id.nunique()` (avg **2.75** items/order) |
| **Total Units Ordered** | **384,079** | $\sum \text{Order Item Quantity}$ |
| **Gross Sales** | **$36,784,735.01** | $\sum \text{Sales}$ (before discount; all statuses) |
| **Total Discounts** | **$3,730,378.40** | $\sum \text{Order Item Discount}$ (avg rate **10.17%**) |
| **Net Sales (After Discount)** | **$33,054,402.38** | $\sum \text{Order Item Total}$ |
| **Total Profit** | **$3,966,902.97** | $\sum \text{Benefit per order}$ (**12.00%** net margin / **10.78%** gross margin) |
| **Avg Profit per Order Item / Order** | **$21.97** / **$60.33** | Median item profit: **$31.52** |
| **Avg Order Value (Gross / Net)** | **$559.45** / **$502.71** | Order-level (`n = 65,752` orders) |
| **Late Delivery Rate (All Items / Shipped)** | **54.83%** / **57.29%** | `98,977` late items (`7,754` canceled shipping excluded from shipped view) |
| **On-Time or Early Rate (Shipped)** | **42.71%** | `32,196` exact on-time + `41,592` advance shipping |
| **Avg Actual vs. Scheduled Days** | **3.50** vs. **2.93** days | Mean delay: **+0.566** days (all) / **+0.565** days (shipped) |

---

## 12 Data-Backed Business Insights

### 1. Systemic Delivery Delays Exceed Half of All Shipped Orders
- **What the data shows:** Across all 180,519 line items, **98,977 (54.83%)** were delivered late, **41,592 (23.04%)** arrived early (`Advance shipping`), **32,196 (17.84%)** arrived exactly on time, and **7,754 (4.30%)** had canceled shipping. Excluding canceled shipments (`n = 172,765`), **57.29%** of shipped items (and **57.31%** of 62,897 shipped unique orders) arrived late.
- **Important pattern:** Delivery delays persist across every year (**57.33%** in 2015, **57.48%** in 2016, **56.96%** in 2017, **58.66%** in Jan 2018) and every calendar month (**56.70%–58.01%** shipped), showing a chronic structural SLA gap rather than a temporary spike.
- **Business impact:** More than half of active customer orders miss their promised delivery window, eroding customer satisfaction and increasing support/expedite exposure.
- **Recommendation:** Audit fulfillment SLAs and carrier handoff processes end-to-end; recalibrate promised lead times where systematic misses occur (see Insights #2 and #3).

### 2. First Class Shipping Misses Its Scheduled SLA 100% of the Time
- **What the data shows:** Among **26,513** shipped non-canceled `First Class` items (**15.41%** of total volume), **100.00%** arrived late (`0` on time, `0` early). Scheduled lead time is **1.00 day**, while actual shipping time is **2.00 days** across every shipped line item (mean delay **+1.00 day**).
- **Important pattern:** Customers paying for `First Class` expedited service never receive 1-day delivery in this 3-year historical record.
- **Business impact:** Severe promise-vs-delivery gap on a premium shipping tier creates refund risk and customer churn.
- **Recommendation:** Immediately align the advertised `First Class` promise to **2 days** (or redesign dispatch cutoffs/carrier lanes if 1-day delivery is commercially required) before promoting it to customers.

### 3. Second Class Averages Double Its Scheduled Duration (+1.99 Days Late)
- **What the data shows:** `Second Class` accounts for **35,216** items (**19.51%** of volume; **33,806** shipped). It schedules **2.00 days** but averages **3.993 actual days** (mean delay **+1.993 days**), resulting in a **79.83% late delivery rate** among shipped items (**76.63%** of all items).
- **Important pattern:** `Second Class` actual transit time (**3.993 days**) is virtually **identical** to `Standard Class` (**3.994 days** shipped!), despite promising half the lead time.
- **Business impact:** `Second Class` delivers Standard-tier speed at a 2-day commitment, creating the largest average schedule miss of any mode.
- **Recommendation:** Review whether `Second Class` orders are actually being routed on the same physical network/carrier tier as `Standard Class`, and either upgrade handling priority or revise the 2-day SLA.

### 4. Standard Class Is the Most Reliable Tier — Yet Still Late ~40% of the Time
- **What the data shows:** `Standard Class` carries **59.69%** of total volume (**107,752** items; **103,153** shipped) with a **4.00-day** schedule and **3.994-day** actual average (mean delay **-0.006 days**). It achieves **60.23%** on-time-or-early delivery (**41,592** early + **20,538** exact on time) and **39.77%** late delivery among shipped items.
- **Important pattern:** Meanwhile, `Same Day` (**5.39%** of volume; **9,293** shipped) averages **0.479 actual days** vs. **0.00 scheduled**, yielding a **47.93%** late rate (**52.07%** on time).
- **Business impact:** Because `Standard Class` drives 60% of volume, even its 39.77% late rate produces **41,023 late items** — more than any other shipping mode (**41.4% of all late items**).
- **Recommendation:** Prioritize operational root-cause tracking (pick/pack cutoffs, regional hub bottlenecks) on `Standard Class` to maximize total volume impact.

### 5. Revenue Is Highly Concentrated in Europe, LATAM, and Pacific Asia
- **What the data shows:** Three markets contribute **79.99%** of gross sales (`$29.42M` of `$36.78M`): **Europe** (**$10.87M**, **29.56%**, profit **$1.17M**), **LATAM** (**$10.28M**, **27.94%**, profit **$1.12M**), and **Pacific Asia** (**$8.27M**, **22.49%**, profit **$857.8K**). `USCA` accounts for **13.77%** (`$5.07M`) and `Africa` **6.24%** (`$2.29M`).
- **Important pattern:** Net profit margins remain tightly clustered across markets (**11.54%** in `Pacific Asia` up to **12.39%** in `USCA`), and late delivery rates (shipped) span a narrow band (**56.84%** in `Africa` to **57.69%** in `Europe`).
- **Business impact:** Operational improvements in `Europe` and `LATAM` affect over half of revenue and **55,787** late items (`27,743` + `28,044`).
- **Recommendation:** Focus SLA improvement pilots first on top-volume regions — especially **Western Europe** (**$5.89M** sales, **58.53%** late shipped) and **Central America** (**$5.67M** sales, **57.11%** late shipped), which together generate **31.42%** of global revenue.

### 6. No Region Is Cumulatively Unprofitable — Yet Delay & Margin Gaps Exist
- **What the data shows:** **0 of 23 Order Regions** show negative cumulative profit. However, **Central Africa** records the **highest late delivery rate (60.15% shipped; +0.640 avg delay days)**, the **highest negative-profit item share (19.92%)**, and the **lowest net margin (11.42%)**. At the other extreme, **Canada** achieves the **lowest late delivery rate (51.60% shipped; +0.391 avg delay days)** and **14.20%** net margin, while **Southern Africa** leads net margin (**15.09%**).
- **Important pattern:** `Western Europe` (**58.53%**), `South of USA` (**58.52%**), `South Asia` (**58.35%**), and `East Africa` (**58.17%**) also exceed the **57.29%** overall shipped late average.
- **Business impact:** Although regional totals are profitable, pockets of elevated late rates expose key markets to SLA risk — notably `Western Europe`, where a 1-percentage-point drop in late items impacts **~259** shipped line items.
- **Recommendation:** Benchmark logistics workflows from `Canada` (51.60% late) and `Caribbean` / `West Africa` against high-delay regions (`Central Africa`, `Western Europe`, `South Asia`).

### 7. Extreme Product Concentration: 10 of 118 Products Drive ~90% of Revenue & Profit
- **What the data shows:** The top **10 products** (out of 118 — **8.47%** of the catalog) generate **$33.10M (89.98%)** of gross sales and **$3.56M (89.70%)** of total profit. The #1 revenue and profit product is **`Field & Stream Sportsman 16 Gun Fire Safe`** (**$6.93M** sales, **$756.2K** profit, **17,325** units), while the #1 unit-demand product is **`Perfect Fitness Perfect Rip Deck`** (**73,698** units, **$4.42M** sales, **$493.8K** profit).
- **Important pattern:** The top 8 products alone drive **84.72%** of gross sales and **84.76%** of profit. Meanwhile, the bottom 10 products generate only **$3.1K–$8.4K** each in cumulative sales (lowest: **`CDs of rock`** at **$3,059.59**).
- **Business impact:** Any fulfillment disruption, pricing error, or stock issue affecting the top 10 SKUs threatens nearly 90% of business revenue.
- **Recommendation:** Establish dedicated service-level monitoring and fulfillment priority for the top 10 revenue/demand SKUs, and conduct a portfolio rationalization review on low-volume tail SKUs.

### 8. Three Products Generated Negative Cumulative Profit (No Category Is Net-Negative)
- **What the data shows:** **0 of 50 categories** are net-negative cumulatively, but **3 of 118 products** ended with negative cumulative profit:
  1. **`SOLE E35 Elliptical`** (`Strength Training`): **-$965.12** on 15 items (-3.65% net margin; 20.00% loss-making items).
  2. **`Bushnell Pro X7 Jolt Slope Rangefinder`** (`Kids' Golf Clubs`): **-$255.95** on 11 items (-4.22% net margin; 27.27% loss-making items).
  3. **`SOLE E25 Elliptical`** (`Basketball`): **-$169.56** on 10 items (-1.80% net margin; 30.00% loss-making items).
- **Important pattern:** All three are high-ticket (`$599.99–$1,999.99`), low-volume SKUs (10–15 orders each), where a small number of steep negative-profit transactions wiped out total margin. *(Note also thin margins on `Strength Training`: **0.68%** net margin on `$48.8K` net sales.)*
- **Business impact:** Small-sample variance matters, yet pricing/cost review on bulky/high-ticket equipment is warranted.
- **Recommendation:** Audit unit cost structure, freight surcharges, and discount caps for `SOLE` ellipticals and `Bushnell` rangefinders before scaling promotion of these SKUs.

### 9. Nearly 1 in 5 Order Items Loses Money — Dragging Total Profit Down by $3.88M
- **What the data shows:** **33,784 order items (18.71%)** — and **13,909 unique orders (21.15%)** — carry negative profit (`Benefit per order < 0`), totaling **-$3,883,547.35** in cumulative losses against **$3,966,902.97** net portfolio profit.
- **Important pattern:** Negative-profit items appear uniformly across **every order status** (~**18.37%–19.84%**), **every market** (**18.58%–18.92%**), **every customer segment** (**18.60%–18.85%**), and **every top category** (~**18.5%–19.6%**).
- **Business impact:** Losses are systemic rather than confined to canceled orders or one product line — nearly $3.9M in gross profit is offset by loss-making line items.
- **Recommendation:** Investigate the upstream cost/pricing driver behind negative `Benefit per order` rows (e.g., unit cost data not included in this dataset, returns/adjustments, or pricing floor rules). Adding cost-of-goods data would unlock root-cause margin recovery.

### 10. Higher Discount Bands Coincide With Lower Margin — Though Linear Correlation Is Near Zero
- **What the data shows:** Across discount bands, **gross profit margin declines monotonically** from **13.09%** at `0%` discount (avg profit **$26.67/item**) to **9.03%** at `20.01%–25%` discount (avg profit **$18.41/item**), while net profit margin shifts from **13.09%** (`0%`) to **11.65%** (`20.01%–25%`). However, raw line-item linear/monotonic correlations between `Order Item Discount Rate` and `Order Item Profit Ratio` are virtually zero (**Pearson r = -0.0027**, **Spearman ρ = -0.0018**), and `Discount Rate` vs. `Benefit per order` is **r = -0.0186**.
- **Important pattern:** Total discounts given amount to **$3.73M** (**10.14%** of gross sales — nearly equal to total profit of **$3.97M**!). Because item-level profit ratios vary dramatically (from **-275%** to **+50%**), individual-row scatter clouds mask the aggregate band-level erosion — **and** correlation does not prove discounting *causes* losses.
- **Business impact:** With **$920K** discounted in the `20.01%–25%` band alone (generating **$369K** profit), aggressive discounting compresses average dollar profit per item.
- **Recommendation:** Test controlled discount-cap experiments (e.g., comparing 10% vs. 20%+ promos on price-elastic SKUs) to measure actual incremental volume lift before extending deep discounts.

### 11. Customer Segments Have Near-Identical Economics & Delivery Experience
- **What the data shows:**
  - **Consumer:** **$19.10M** gross sales (**51.91%**), **$2.07M** profit (**52.27%**), **199,234** units, **12.08%** net margin, **$559.68** AOV, **57.31%** late (shipped).
  - **Corporate:** **$11.17M** gross sales (**30.36%**), **$1.20M** profit (**30.32%**), **116,560** units, **11.99%** net margin, **$562.47** AOV, **57.08%** late (shipped).
  - **Home Office:** **$6.52M** gross sales (**17.73%**), **$690.8K** profit (**17.42%**), **68,285** units, **11.79%** net margin, **$553.67** AOV, **57.59%** late (shipped).
- **Important pattern:** Average order value, profit margin, negative-profit rate (~18.6%–18.9%), and late delivery rate (~57.1%–57.6%) are practically indistinguishable across all three segments.
- **Business impact:** Currently, `Corporate` and `Home Office` receive no apparent SLA advantage over `Consumer` accounts.
- **Recommendation:** Evaluate differentiated SLA commitments, account tiers, or shipping guarantees for high-value `Corporate` accounts (`$11.17M` sales) to improve retention and B2B competitiveness.

### 12. Major Structural Shifts Require Care in Time-Series & Order-Status Reporting
- **What the data shows:**
  - **Full-year YoY (2015–2017):** Gross sales edged down slightly from **$12.34M** (2015) and **$12.30M** (2016) to **$11.81M** (2017; **-4.0% YoY**), while total profit remained nearly flat (**$1.32M → $1.31M → $1.30M**) and unique orders **rose** (**20,904 → 20,859 → 21,866**).
  - **Oct 2017 – Jan 2018 catalog shift:** Unique orders jumped **+22%** (~1,720 → **2,123/month**), yet gross sales plunged **-71%** from peak **`2017-09` ($1.14M, AOV $663.83)** to **`2018-01` ($331.7K, AOV $156.22)** as the dataset shifted from multi-item sporting goods to single-item catalog departments (`Discs Shop`, `Book Shop`, `Health and Beauty`, `Technology`). **Note:** `2018` is a partial year (January only).
  - **Order-status realization gap:** Out of **$36.78M** headline gross sales, only **$16.12M (43.8%)** is `COMPLETE` or `CLOSED`, while **$1.57M (4.27%; 2,855 unique orders)** is `CANCELED` or `SUSPECTED_FRAUD` (and **$12.23M** is `PENDING` / `PENDING_PAYMENT`).
- **Business impact:** Treating headline sales as realized revenue or comparing partial-year 2018 directly against full-year 2017 would mislead executives.
- **Recommendation:** In downstream SQL/Excel/Power BI dashboards (Stages 4–6), always provide an **Order Status filter** (separating realized vs. open vs. canceled/fraud revenue), flag `2018-01` as partial-year, and display **rolling Market coverage caveats** alongside monthly trends.
