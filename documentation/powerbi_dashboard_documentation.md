# Stage 6: Power BI Business Intelligence Dashboard Documentation

**Project:** Supply Chain Analytics & Optimization  
**Power BI Project Path:** [powerbi/Supply_Chain_Analytics.pbip](../powerbi/Supply_Chain_Analytics.pbip)  
**Semantic Model (TMDL):** `powerbi/Supply_Chain_Analytics.SemanticModel/`  
**Report Definition (7 Pages, PBIR Format):** `powerbi/Supply_Chain_Analytics.Report/definition/pages/` *(upgraded natively by Power BI Desktop from legacy `report.json`)*  
**Corporate Theme:** [powerbi/Supply_Chain_Theme.json](../powerbi/Supply_Chain_Theme.json)  
**Data Source:** `data/processed/supply_chain_cleaned.csv` *(read-only, 180,519 rows × 39 clean columns, 0 PII)*

> **Honest Technical Note on `.pbix` Binary Creation:**  
> Microsoft Power BI Desktop (`2.161.851.0` installed on this machine) does **not** expose a headless COM/CLI API to synthesize or save binary `.pbix` files (which contain an opaque compressed VertiPaq `DataModel`). Rather than fabricating an invalid `.pbix` file, this stage delivers the **official Microsoft Power BI Project (`.pbip` + TMDL + PBIR-Legacy `report.json`)** format — ready to open natively in Power BI Desktop in 3 clicks:
>
> 1. Double-click **`powerbi/Supply_Chain_Analytics.pbip`** in Power BI Desktop *(if prompted, enable **File → Options → Preview features → Power BI Project (.pbip) save option**)*.
> 2. Click **Refresh** on the Home ribbon to import all **180,519 rows** into VertiPaq.
> 3. Click **File → Save As → `powerbi/Supply_Chain_Analytics.pbix`**.

---

## 1. Star Schema Data Model

All `Many-to-One` relationships were verified **100% `1:1` on dimension keys** via SQLite prior to model creation (0 duplicates, 0 ambiguous many-to-many joins):

```mermaid
erDiagram
    Dim_Date ||--o{ Fact_OrderItems : "Date -> Order Date"
    Dim_Product ||--o{ Fact_OrderItems : "Product Card Id"
    Dim_Customer ||--o{ Fact_OrderItems : "Customer Id"
    Dim_Region ||--o{ Fact_OrderItems : "Order Region"
    Fact_OrderItems {
        int Order_Item_Id PK
        int Order_Id
        int Customer_Id FK
        int Product_Card_Id FK
        date Order_Date FK
        text Order_Region FK
        text Shipping_Mode
        text Delivery_Status
        text Order_Status
        int Order_Item_Quantity
        float Sales
        float Order_Item_Discount
        float Order_Item_Total
        float Benefit_per_order
    }
    Dim_Date {
        date Date PK
        int Year
        text Year_Completeness
        text Quarter
        text Year_Month
    }
    Dim_Product {
        int Product_Card_Id PK
        text Product_Name
        int Category_Id
        text Category_Name
        text Department_Name
        float Product_Price
    }
    Dim_Customer {
        int Customer_Id PK
        text Customer_Segment
        text Customer_City
        text Customer_State
        text Customer_Country
    }
    Dim_Region {
        text Order_Region PK
        text Market
    }
```

- **`Fact_OrderItems`:** 180,519 rows (`Order Item Id` PK; `Discount Band` sorted 1–6 via Power Query).
- **`Dim_Date`:** 1,127 days (`2015-01-01` to `2018-01-31`), marked as `Time` table with `Year Completeness` flagging `2018` as *Partial Year (Jan only)*.
- **`Dim_Product`:** 118 distinct SKUs (preserves dual `Category Id`s `13`/`37` for `'Electronics'`).
- **`Dim_Customer`:** 20,652 distinct customers (**0 PII**; pseudonymous `Customer Id` + coarse geography only).
- **`Dim_Region`:** 23 distinct Order Regions mapped cleanly to 5 Markets.
- **`_Measures`:** Dedicated measure table organizing **39 reusable DAX measures** into 6 display folders (see [powerbi_dax_measures.md](powerbi_dax_measures.md)).

---

## 2. Report Pages (7 Pages, `1280 × 720` Corporate Layout)

| # | Page Name | KPI Cards | Core Visuals | Preview Image |
|---:|---|---:|---|---|
| 1 | **Executive Overview** | 8 | Market Sales & Profit, Late % by Mode, Monthly Sales Trend (`2018*`), Delivery Status breakdown | [01_executive_overview.png](../images/stage6/01_executive_overview.png) |
| 2 | **Delivery Performance** | 5 | Scheduled vs. Actual Days, Late % by Region, Monthly Late % Trend, Late/On-Time/Advance by Mode (`Exact On-Time Delivery Rate` = 18.64%) | [02_delivery_performance.png](../images/stage6/02_delivery_performance.png) |
| 3 | **Regional Performance** | 0 | Market Sales, All 23 Regions Sales, All 23 Regions Profit, Margin & Late % comparison *(no map — see Caveat below)* | [03_regional_performance.png](../images/stage6/03_regional_performance.png) |
| 4 | **Product Performance** | 0 | **Top 10 Products by Gross Sales**, **Top 10 Products by Total Profit**, Category Sales vs. Profit, Dept. Units & Sales, **Loss-Making Products (Profit < 0)** | [04_product_performance.png](../images/stage6/04_product_performance.png) |
| 5 | **Profitability Analysis** | 5 | Discount Band Sales/Net/Profit, Net Margin by Discount Band, Order Status realization, Segment Margin | [05_profitability_analysis.png](../images/stage6/05_profitability_analysis.png) |
| 6 | **Customer Analysis** | 4 | Segment Revenue & Profit, Unique Orders & AOV, Late % by Segment, Payment Type Fraud (`100% TRANSFER`) | [06_customer_analysis.png](../images/stage6/06_customer_analysis.png) |
| 7 | **Time-Series Analysis** | 4 | Monthly Gross/Net Sales, Monthly Profit, Monthly Unique Orders, Full-Year YoY (`2018` flagged partial) | [07_time_series_analysis.png](../images/stage6/07_time_series_analysis.png) |

---

## 3. Interactive Features

- **5 Synchronized Slicers on Every Page:** `Market` (`Dim_Region`), `Order Region` (`Dim_Region`), `Shipping Mode` (`Fact_OrderItems`), `Customer Segment` (`Dim_Customer`), and `Order Date` (`Dim_Date`).
- **Cross-Filtering:** `drillFilterOtherVisuals = true` enabled across all charts/cards.
- **Recommended Post-Open Enhancements in Power BI Desktop UI:**
  - Sync slicers across pages via **View → Sync Slicers** if global persistence is desired.
  - Add **Top N = 10** visual filter on Page 4 SKU charts (and a `< 0` filter duplicate visual for the 3 loss-making SKUs).
  - Configure optional **Drill-Through** page targeting `Dim_Region[Order Region]` or `Dim_Product[Product Name]` and custom **Report Tooltip** page exposing `Net Profit Margin`, `Average Shipping Delay`, and `Negative Profit Item %`.

---

## 4. Portable Data Source Configuration (`p_DataFolderPath`)

Power Query's `File.Contents()` requires an absolute local path or URL and cannot read OS-relative paths directly. To make this project portable across machines and GitHub clones, all 4 CSV-backed tables (`Fact_OrderItems`, `Dim_Product`, `Dim_Customer`, `Dim_Region`) reference a **single shared Power Query parameter** defined in `SemanticModel/definition/expressions.tmdl`:

```powerquery
p_DataFolderPath = "C:\path\to\Supply-Chain-Analytics\data\processed"
```

When moving or cloning the repository, replace `C:\path\to\Supply-Chain-Analytics\data\processed` with your own local `data\processed` folder path inside Power BI Desktop (**Home → Transform data → Edit parameters → `p_DataFolderPath`**), click **OK**, then click **Refresh** (and **Apply changes** if prompted).

---

## 5. Data Accuracy, Validation Status & Limitations

- **Order vs. Item Granularity:** Every KPI uses `DISTINCTCOUNT(Fact_OrderItems[Order Id])` for unique orders (**65,752**) and `COUNTROWS` for line items (**180,519**).
- **Shipped vs. Canceled & Exact On-Time Naming:** Primary `Late Delivery Rate` (**57.29%**) excludes `7,754` `Shipping canceled` items (`Late Delivery Rate (All)` = **54.83%**). Exact on-time deliveries (**18.64%** shipped) are explicitly named **`Exact On-Time Delivery Rate`** so viewers do not confuse it with **`On-Time or Early Rate`** (**42.71%** = `18.64%` exact + `24.07%` advance).
- **Power BI Desktop Validation Status:** JSON schema and TMDL structure checks confirm valid syntax, **but** live interactive validation inside Power BI Desktop (opening `.pbip`, refreshing VertiPaq, clicking every visual/slicer, and saving `.pbix`) **must be performed in the Power BI Desktop UI** — automated checks cannot prove interactive runtime rendering or cross-filtering behavior.
- **No Map Visual Used:** Per Stage 6 accuracy rules, geographic map visuals were omitted because `Order Zipcode` is **86.24% null**, `Order City`/`Order State` contain upstream `?` artifacts, and `Latitude`/`Longitude` reflect **customer-side** coordinates rather than order destinations.
- **Partial-Year & Coverage Caveats:** `2018` contains **January only**; Markets exhibit rolling monthly coverage; Oct 2017–Jan 2018 reflects a catalog shift; correlation/discount bands do **not** imply causation.
- **Out-of-Scope Data:** Supplier-level, inventory/warehouse, COGS, and return-reason fields do not exist in DataCo and are not displayed.
