# Supply Chain Analytics & Optimization

[![Interactive Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0E7C66?style=for-the-badge&logo=githubpages&logoColor=white)](https://darshanalaarun09-sys.github.io/Supply-Chain-Analytics/)
[![Power BI](https://img.shields.io/badge/Power%20BI-7--Page%20Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](#7-power-bi-dashboard-screenshots)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#4-tools-and-technologies)
[![SQLite](https://img.shields.io/badge/SQL-SQLite%203-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](#11-sql-analysis)
[![Excel](https://img.shields.io/badge/Excel-Interactive%20Workbook-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)](#12-excel-analysis)

An end-to-end, recruiter-ready **Supply Chain Data Analytics & Optimization** portfolio project analyzing global fulfillment SLAs, shipping-mode performance, regional profitability, SKU Pareto concentration, customer retention cohorts, and payment risk across **`180,519` order items** and **`65,752` unique orders** (Jan 2015 – Jan 2018\*).

> ### Explore Without Installing Anything
> - **One-Page Case Study:** **[CASE_STUDY.md](CASE_STUDY.md)** *(Problem, data, approach, 3 key findings, recommendations, limitations & tools in simple English)*
> - **Interactive Live Demo:** **[https://darshanalaarun09-sys.github.io/Supply-Chain-Analytics/](https://darshanalaarun09-sys.github.io/Supply-Chain-Analytics/)** *(HTML/CSS/JS + Chart.js on GitHub Pages — sanitized, zero-PII pre-aggregated cubes matching project KPIs exactly)*
> - **Repository:** [https://github.com/darshanalaarun09-sys/Supply-Chain-Analytics](https://github.com/darshanalaarun09-sys/Supply-Chain-Analytics)
> - **Key Verified KPIs:** **\$36.78M** Gross Sales · **\$33.05M** Net Sales · **\$3.97M** Profit (**12.00%** Net Margin) · **65,752** Unique Orders · **384,079** Units Sold · **57.29%** Late Delivery Rate *(Shipped)*

---

## 1. Project Overview

Global commerce teams must balance delivery reliability, shipping-tier promises, discounting discipline, and customer profitability across diverse regions. This project builds a reproducible **six-stage analytics pipeline** that preserves raw source data read-only, strips personal identifiers, reconciles every KPI identically across **Python, SQLite, Excel, Power BI, and the interactive web demo**, and translates verified findings into prioritized management actions.

| Metric | Verified Value | Definition / Scope |
|---|---:|---|
| **Order Items** | **180,519** | Unique `Order Item Id` rows |
| **Unique Orders** | **65,752** | Distinct `Order Id` (`2.75` avg items/order) |
| **Total Units Sold** | **384,079** | `SUM(Order Item Quantity)` |
| **Gross Sales** | **\$36,784,735.01** | `SUM(Sales)` before discounts |
| **Net Sales** | **\$33,054,402.38** | `SUM(Order Item Total)` after `\$3.73M` discounts |
| **Total Profit** | **\$3,966,902.97** | `SUM(Benefit per order)` |
| **Net Profit Margin** | **12.00%** | `Total Profit ÷ Net Sales` (`10.78%` gross) |
| **Gross Average Order Value** | **\$559.45** | `Gross Sales ÷ Unique Orders` (`\$502.71` net) |
| **Late Delivery Rate (Shipped)** | **57.29%** | `98,977 / 172,765` non-canceled (`54.83%` all) |
| **Exact On-Time Delivery Rate** | **18.64%** | `32,196 / 172,765` shipped (`scheduled = actual`) |
| **Advance Delivery Rate** | **24.07%** | `41,592 / 172,765` shipped (combined on-time/early: **`42.71%`**) |
| **Average Shipping Delay** | **+0.565 days** | Mean `Actual − Scheduled` across shipped items |

---

## 2. Business Problem

Using three years of transactional order history, leadership needs objective answers to five core operational questions:
1. **Where are delivery SLAs failing?** Which shipping modes, markets, and regions drive late deliveries and delays?
2. **Where are revenue and profit concentrated?** Which SKUs, categories, and regions drive returns — and which SKUs lose money?
3. **How do discounts and order statuses affect realized margin?** How large is negative-profit item exposure?
4. **Where is payment / fraud risk concentrated?** Which payment methods drive canceled and suspected-fraud orders?
5. **Who are the highest-value customers?** How do repeat-order cohorts compare with one-time buyers?

---

## 3. Project Architecture

See the full editable Mermaid diagram and technology matrix in **[documentation/project_architecture.md](documentation/project_architecture.md)**.

```text
DataCo Raw CSV (cp1252, read-only, 180,519 x 53)
        │
        ▼
Python Data Cleaning & QA (scripts/data_cleaning.py) ──► supply_chain_cleaned.csv (180,519 x 39, UTF-8, 0 PII)
        │
        ├──► Stage 3: Python EDA (scripts/eda_analysis.py, 11 charts, 6 CSV reports)
        ├──► Stage 4: SQLite SQL (sql/01–08, 108.09 MB DB, 39 queries, 33/33 MATCH)
        ├──► Stage 5: Excel Analytics (8 sheets, PivotTable, PivotChart, 4 Slicers, 0 errors)
        ├──► Stage 6: Power BI PBIP (Star Schema, 39 DAX measures, 7 pages, 28 Dropdown slicers)
        └──► Interactive Live Demo (live-demo/, GitHub Pages, sanitized pre-aggregated cubes)
                                │
                                ▼
             Business Insights & Recommendations
```

---

## 4. Tools and Technologies

| Layer | Technologies | Purpose |
|---|---|---|
| **Data Cleaning & EDA** | Python 3.12, `Pandas`, `NumPy`, `Jupyter` | Encoding validation, cleaning, profiling, statistical EDA |
| **Static Charts** | `Matplotlib`, `Seaborn` | QA diagnostics & 11 Stage 3 EDA visualizations |
| **Database & SQL** | `SQLite 3`, CTEs, Window Functions, `JOINs` | Indexed `108.09 MB` DB, 39 analytical & validation queries |
| **Spreadsheet BI** | Microsoft Excel, `OpenPyXL`, PowerShell COM | 8-sheet workbook, 180,519-row Table, PivotTable, 4 Slicers |
| **Enterprise BI** | Power BI Desktop (`PBIP`/`TMDL`/`PBIR`), `Power Query M`, `DAX` | Star Schema model, 39 DAX measures, 7-page dashboard |
| **Web Live Demo** | HTML5, CSS3, JavaScript (ES6), `Chart.js 4`, GitHub Pages | Zero-backend interactive recruiter dashboard |

---

## 5. Six Development Stages

1. **Stage 1 — Setup & Raw Verification:** Structured portfolio layout, preserved unmodified Mendeley CSVs (`91.47 MB`), verified encoding (`cp1252`) and dimensions (`180,519 × 53`).
2. **Stage 2 — Python Data Cleaning & QA:** Converted `cp1252 → UTF-8`, stripped 5 direct PII columns & 9 non-informative/duplicate columns (`180,519 × 39`, `0` rows dropped, `0` new nulls).
3. **Stage 3 — Exploratory Data Analysis:** Delivery SLAs, shipping modes, regional trends, SKU Pareto, discount bands, segments, and time series (11 charts + 6 CSVs).
4. **Stage 4 — SQL Analysis (SQLite 3):** Built indexed `supply_chain.db`, ran 39 SQL queries across 7 scripts, reconciled `33/33` KPIs identically against Python.
5. **Stage 5 — Excel Analytics & Interactive Dashboard:** 8-sheet corporate workbook with full 180,519-row Table, PivotTable, PivotChart, 4 Slicers, and `0` formula errors.
6. **Stage 6 — Power BI Dashboard & Live Polish:** Star Schema model, 39 DAX measures, 7 PBIR pages, 28 unclipped Dropdown slicers, `HASONEVALUE`-guarded YoY %, live refresh & 7 genuine `1920 × 1029` Desktop screenshots.

---

## 6. Interactive Live Demo

Launch the browser dashboard directly — **no downloads, Power BI license, or backend required**:

**[Open Interactive Live Demo](https://darshanalaarun09-sys.github.io/Supply-Chain-Analytics/)**

- **6 Interactive Sections:** Executive Overview, Delivery & Shipping, Products & Categories, Profitability & Risk, Customers & Cohorts, and About & Limitations.
- **Global Filters + Cascading Dropdowns:** `Year`, `Market`, `Order Region` *(cascades by Market)*, `Shipping Mode`, `Customer Segment`, and **`Reset Filters`**.
- **Exact Math & Privacy:** Powered by `live-demo/data/demo_data.json` (`333.2 KB`, zero PII, sanitized pre-aggregated cubes built directly from `supply_chain_cleaned.csv`). Core KPIs and Market/Region/Mode/Segment charts match Stages 3–6 across all 5 filters; Monthly, Product, Discount, and Payment charts filter cleanly by 4 dimensions with transparent UI badges.
- **Responsive Design:** Tested for desktop and mobile viewports with interactive Chart.js tooltips and built-in Power BI screenshot gallery.

---

## 7. Power BI Dashboard Screenshots

All seven screenshots below were captured live from **Power BI Desktop (`2.161.851.0`)** at **`1920 × 1029`** after final visual and DAX polish (`powerbi/Supply_Chain_Analytics.pbip`, unfiltered default state).

### 1. Executive Overview
![Executive Overview — Power BI Desktop](images/powerbi_screenshots/executive_overview.png)

### 2. Delivery Performance
![Delivery Performance — Power BI Desktop](images/powerbi_screenshots/delivery_performance.png)

### 3. Regional Performance
![Regional Performance — Power BI Desktop](images/powerbi_screenshots/regional_performance.png)

### 4. Product Performance
![Product Performance — Power BI Desktop](images/powerbi_screenshots/product_performance.png)

### 5. Profitability Analysis
![Profitability Analysis — Power BI Desktop](images/powerbi_screenshots/profitability_analysis.png)

### 6. Customer Analysis
![Customer Analysis — Power BI Desktop](images/powerbi_screenshots/customer_analysis.png)

### 7. Time-Series Analysis
![Time-Series Analysis — Power BI Desktop](images/powerbi_screenshots/time_series_analysis.png)

> **Live Polish Verified:** Untruncated `Executive Overview` KPI cards (`22pt`), 28 unclipped **Dropdown** slicers across all 7 pages, accurate Page 2 card title (`Avg Actual Shipping Days`), `HASONEVALUE(Dim_Date[Year])`-guarded `YoY Gross Sales % (Select 1 Year)` (`(Blank)` unfiltered; **`-67.8%`** for `Jan 2018`), and `0.00%` instead of `(Blank)` for `First Class` Exact On-Time / Advance rates. See [powerbi_final_polish_report.md](documentation/powerbi_final_polish_report.md).

---

## 8. Key Business Insights

1. **Systemic SLA misses:** **57.29%** of shipped items arrive late every year (`56.96%–57.48%` in 2015–2017) and every month (`56.70%–58.01%`).
2. **Expedited tiers miss SLAs:** **`First Class`** is **100.00%** late (`2.00` actual vs. `1.00` scheduled); **`Second Class`** is **79.83%** late (`3.993` actual vs. `2.00` scheduled — virtually identical to `Standard Class`).
3. **Largest delay volume:** **`Standard Class`** (`59.69%` share) generates **41,023 late items** (**41.4%** of all late volume); **Western Europe** (`\$5.89M`, `58.53%` late) and **Central America** (`\$5.67M`, `57.11%` late) carry the biggest regional exposure.
4. **Extreme SKU concentration:** Top **10 of 118 SKUs** drive **89.98%** of gross sales (`\$33.10M`) and **89.70%** of profit (`\$3.56M`); **3 SKUs** have negative cumulative profit (`SOLE E35 Elliptical` `-\$965.12`, `Bushnell Pro X7` `-\$255.95`, `SOLE E25 Elliptical` `-\$169.56`).
5. **Widespread item losses:** **33,784 items (`18.71%`)** carry negative profit totaling **`-\$3.88M`**, spread evenly across markets, segments, and statuses.
6. **Payment risk concentration:** **100.00%** of **`SUSPECTED_FRAUD`** (`4,062` items) and **`CANCELED`** (`3,692` items) occur on **`TRANSFER`** payments (`15.54%` combined; `DEBIT`, `PAYMENT`, and `CASH` = `0.00%`).
7. **Repeat customer dominance:** Customers with **`4+` orders (`40.76%`)** generate **78.25%** of gross sales (`\$28.78M`), vs. **7.60%** from one-time buyers (`43.02%`).

---

## 9. Business Recommendations

Full details, problems, expected benefits, KPIs, and horizons are in **[documentation/business_recommendations.md](documentation/business_recommendations.md)**.

| Focus Area | Recommended Action | Primary KPIs |
|---|---|---|
| **Overall Delivery Performance** | Audit pick/pack cutoffs and carrier handoffs; pilot SLA fixes in `Standard Class`, `Western Europe`, and `Central America`; benchmark against `Canada` (`51.60%` late). | `Late Delivery Rate` (Shipped), `On-Time or Early Rate`, `Average Shipping Delay` |
| **First & Second Class Delays** | Audit physical lane separation vs. `Standard Class`; align advertised promises with actual delivery capability. | `Late Delivery Rate`, `Avg Actual vs. Scheduled Days` by `Shipping Mode` |
| **Loss-Making Products & Margin** | Review pricing, freight surcharges, and discount floors on the 3 loss-making SKUs; integrate COGS/returns data; run controlled discount-cap tests. | `Negative Profit Item %`, `Total Profit` & `Net Profit Margin` by SKU / `Discount Band` |
| **Customer Retention** | Protect SLA reliability for `4+` order and `Corporate` accounts (`\$11.17M` sales); target second-order onboarding for one-time buyers. | Repeat cohort sales/profit share, `AOV`, segment `Late Delivery Rate` |
| **High-Revenue Core Products** | Dedicate SLA and margin monitoring to Top 10 SKUs; keep `Electronics` dual `Category Id`s (`13`/`37`) distinct in reporting. | Top 10 SKU sales/profit share, `Late Delivery Rate`, `Net Profit Margin` |
| **Profitability & Ops Monitoring** | Track `COMPLETE`/`CLOSED` vs. open vs. non-realized (`\$1.57M`) revenue; review `TRANSFER` fraud checks; flag `2018-01` as partial-year. | `Realized` vs. `Non-Realized Gross Sales`, `SUSPECTED_FRAUD %`, complete-year `YoY` |

---

## 10. Data Cleaning and Validation

- **Encoding fix:** Strict UTF-8 fails on byte `0xE1`; selected **`cp1252`** (correctly decoding Windows-1252 characters vs. `latin-1` control codes) and exported **`utf-8`**.
- **Privacy & schema pruning:** Removed **5 direct PII/credential columns** (`Customer Password`, `Customer Email`, `Customer Fname`, `Customer Lname`, `Customer Street`), **3 non-informative columns** (`Product Description`, `Product Status`, `Product Image`), and **6 exact duplicate columns** (`max_abs_diff = 0.0`).
- **Result:** **`180,519` rows × `39` columns** (`0` rows dropped, `0` new nulls introduced, `21,604` whitespace cells trimmed, raw SHA-256 unchanged).
- **Docs:** [data_quality_report.md](documentation/data_quality_report.md) · [cleaning_decisions.md](documentation/cleaning_decisions.md) · [01_data_quality_assessment.ipynb](notebooks/01_data_quality_assessment.ipynb)

---

## 11. SQL Analysis

- Built `data/processed/supply_chain.db` (**108.09 MB**, `PRIMARY KEY ("Order Item Id")`, **11 analytical indexes**, exact SQL `NULL` handling).
- Executed **39 documented queries** across 7 `.sql` scripts (`sql/02`–`sql/08`) demonstrating CTEs, `JOINs`, `GROUP BY`/`HAVING`, `CASE WHEN`, `ROW_NUMBER()`, `RANK()`, `LAG()`, running Pareto sums, and SQLite date functions.
- Reconciled **`33 / 33` KPIs** identically against Stage 3 Python.
- **Docs:** [sql_analysis_report.md](documentation/sql_analysis_report.md) · [sql_data_dictionary.md](documentation/sql_data_dictionary.md)

---

## 12. Excel Analysis

- Reproducible build (`scripts/build_excel_workbook.py` + `scripts/enhance_excel_com.ps1`) generates **`excel/Supply_Chain_Analytics.xlsx`** (`66.68 MB`, git-ignored).
- **8 worksheets:** `Executive Summary`, `Delivery Analysis`, `Regional Analysis`, `Product Analysis`, `Profitability Analysis`, `Customer Segmentation`, `Monthly Trends`, `Data` (`180,519`-row `tbl_SupplyChain`).
- Features **21 Excel Tables**, **25 charts**, **live PivotTable + PivotChart**, **4 Slicers**, Data Validation dropdowns, conditional formatting, and **`0` formula errors** on `CalculateFullRebuild()`.
- **Docs:** [excel_dashboard_documentation.md](documentation/excel_dashboard_documentation.md) · [excel_kpi_definitions.md](documentation/excel_kpi_definitions.md)

---

## 13. Power BI Dashboard

- **Format:** Source-controlled Power BI Project (`powerbi/Supply_Chain_Analytics.pbip`, `TMDL` Semantic Model + `PBIR` Report — no opaque binary needed in Git).
- **Data Model:** Star Schema (`Fact_OrderItems` + `Dim_Date`, `Dim_Product`, `Dim_Customer`, `Dim_Region` + `_Measures`) with **39 reusable DAX measures** across 6 display folders and portable **`p_DataFolderPath`** parameter.
- **7 Report Pages (`97` visuals, `133/133` valid bindings):** `Executive Overview`, `Delivery Performance`, `Regional Performance`, `Product Performance`, `Profitability Analysis`, `Customer Analysis`, and `Time-Series Analysis`.
- **Docs:** [powerbi_dashboard_documentation.md](documentation/powerbi_dashboard_documentation.md) · [powerbi_dax_measures.md](documentation/powerbi_dax_measures.md) · [powerbi_troubleshooting_report.md](documentation/powerbi_troubleshooting_report.md) · [stage6_kpi_reconciliation.md](documentation/stage6_kpi_reconciliation.md) · [powerbi_final_validation_report.md](documentation/powerbi_final_validation_report.md) · [powerbi_final_polish_report.md](documentation/powerbi_final_polish_report.md)

---

## 14. How to Reproduce the Project

### 1. Clone & Install Python Dependencies
```powershell
git clone https://github.com/darshanalaarun09-sys/Supply-Chain-Analytics.git
cd Supply-Chain-Analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Download the Dataset
Download from Mendeley Data (`https://data.mendeley.com/datasets/8gx2fvg2k6/1`) and place `DataCoSupplyChainDataset.csv` and `DescriptionDataCoSupplyChain.csv` unmodified inside `data/raw/`.

### 3. Run Stages 2–5
```powershell
python scripts/data_cleaning.py
python scripts/eda_analysis.py
python sql/01_database_setup.py

# Stage 5 Excel build (Windows Excel required for COM PivotTable/Slicers step)
python scripts/build_excel_workbook.py
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/enhance_excel_com.ps1
```

### 4. Open Power BI Project & Configure `p_DataFolderPath`
1. Open [powerbi/Supply_Chain_Analytics.pbip](powerbi/Supply_Chain_Analytics.pbip) in Power BI Desktop.
2. Go to **Home → Transform data → Edit parameters → `p_DataFolderPath`**.
3. Replace the generic placeholder `C:\path\to\Supply-Chain-Analytics\data\processed` with your local path containing `supply_chain_cleaned.csv`.
4. Click **OK → Apply changes → Refresh**.

---

## 15. Dataset Source

- **Dataset:** DataCo SMART Supply Chain for Big Data Analysis
- **Authors:** Fabian Constante, Fernando Silva, and António Pereira (2019)
- **Source:** [Mendeley Data (Version 1)](https://data.mendeley.com/datasets/8gx2fvg2k6/1) · **DOI:** `10.17632/8gx2fvg2k6.1`
- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
- **Citation (APA):** Constante, F., Silva, F., & Pereira, A. (2019). *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS* (Version 1) [Data set]. Mendeley Data. https://doi.org/10.17632/8gx2fvg2k6.1

---

## 16. Data Limitations

- **Out-of-scope fields:** No supplier IDs, inventory/stock-on-hand levels, warehouse IDs, unit COGS, or return-reason codes exist in DataCo.
- **Partial-year `2018`:** Contains **January 2018 only** (`2,123` orders). YoY comparisons strictly use complete years (`2015–2017`) or January-to-January (`-67.8%` gross sales).
- **Rolling Market coverage:** Each Market appears only in a subset of calendar months in the source dataset.
- **Oct 2017 – Jan 2018 catalog shift:** Orders rose ~22% while revenue dropped ~71% as product mix shifted toward lower-priced items.
- **Upstream artifacts (preserved & documented):** `Order Zipcode` is `86.24%` null; zip codes `< 10000` lost leading zeros; `Order City`/`Order State` contain pre-existing `?` characters; `0.06` discount rate reflects `~5.5%` rounded to 2 decimals; `Electronics` maps to two department-scoped `Category Id`s (`13` Footwear, `37` Outdoors).
- **Correlation ≠ causation:** Discount-band margin shifts and correlations reflect observed associations only.

---

## 17. Author

**Arun Darshanala** (`darshanalaarun09-sys`)  
- **GitHub:** [https://github.com/darshanalaarun09-sys](https://github.com/darshanalaarun09-sys)  
- **Project Repo:** [https://github.com/darshanalaarun09-sys/Supply-Chain-Analytics](https://github.com/darshanalaarun09-sys/Supply-Chain-Analytics)  
- **Live Demo:** [https://darshanalaarun09-sys.github.io/Supply-Chain-Analytics/](https://darshanalaarun09-sys.github.io/Supply-Chain-Analytics/)

### Full Documentation Index
- **Architecture & Audits:** [project_architecture.md](documentation/project_architecture.md) · [final_project_audit.md](documentation/final_project_audit.md) · [github_readiness_report.md](documentation/github_readiness_report.md)
- **Recommendations:** [business_recommendations.md](documentation/business_recommendations.md)
- **Dataset & QA:** [dataset_info.md](documentation/dataset_info.md) · [dataset_verification_report.md](documentation/dataset_verification_report.md) · [data_quality_report.md](documentation/data_quality_report.md) · [cleaning_decisions.md](documentation/cleaning_decisions.md)
- **EDA & SQL:** [eda_methodology.md](documentation/eda_methodology.md) · [eda_business_insights.md](documentation/eda_business_insights.md) · [sql_analysis_report.md](documentation/sql_analysis_report.md) · [sql_data_dictionary.md](documentation/sql_data_dictionary.md)
- **Excel:** [excel_dashboard_documentation.md](documentation/excel_dashboard_documentation.md) · [excel_kpi_definitions.md](documentation/excel_kpi_definitions.md)
- **Power BI:** [powerbi_dashboard_documentation.md](documentation/powerbi_dashboard_documentation.md) · [powerbi_dax_measures.md](documentation/powerbi_dax_measures.md) · [powerbi_troubleshooting_report.md](documentation/powerbi_troubleshooting_report.md) · [stage6_kpi_reconciliation.md](documentation/stage6_kpi_reconciliation.md) · [powerbi_final_validation_report.md](documentation/powerbi_final_validation_report.md) · [powerbi_final_polish_report.md](documentation/powerbi_final_polish_report.md)
