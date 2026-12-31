# Dataset Information: DataCo SMART Supply Chain Dataset

> **Verification Status:** Metadata below is compiled from the official Mendeley Data listing and published dataset documentation. Actual row counts, column names, encoding, missing values, and date ranges **must be verified locally** once the raw files are downloaded and inspected in Stage 2.

---

## 1. Source & Attribution

| Attribute | Details |
|---|---|
| **Official Title** | DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS |
| **Authors** | Fabian Constante, Fernando Silva, António Pereira |
| **Year** | 2019 |
| **Source URL (v1)** | https://data.mendeley.com/datasets/8gx2fvg2k6/1 |
| **DOI (v1)** | `10.17632/8gx2fvg2k6.1` |
| **Version Note** | Mendeley Data hosts Version 1 (`8gx2fvg2k6/1`) as referenced for this project; newer versions (up to Version 5) also exist on Mendeley. Confirm the downloaded version before Stage 2 profiling. |
| **License** | Creative Commons Attribution 4.0 International (CC BY 4.0) |

### Academic Citation (APA)
> Constante, F., Silva, F., & Pereira, A. (2019). *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS* (Version 1) [Data set]. Mendeley Data. https://doi.org/10.17632/8gx2fvg2k6.1

---

## 2. Expected Raw Files

Place all downloaded files directly inside `data/raw/` without modifying them:

| Filename | Type | Purpose | Local Status |
|---|---|---|---|
| `DataCoSupplyChainDataset.csv` | Structured CSV | Primary transactional dataset covering orders, customers, products, sales, shipping, and delivery status. | **Missing (not yet downloaded)** |
| `DescriptionDataCoSupplyChain.csv` | Metadata CSV | Official companion data dictionary describing variables in the main dataset. | **Missing (not yet downloaded)** |
| `tokenized_access_logs.csv` | Unstructured / Log CSV | Clickstream and web access logs associated with product browsing/activity. | **Missing (not yet downloaded)** |

---

## 3. Reported Structure of Primary Dataset (`DataCoSupplyChainDataset.csv`)

- **Reported Rows:** 180,519 order-item transaction records *(pending local verification)*
- **Reported Columns:** 53 attributes *(pending local verification)*
- **Reported Time Span:** 2015–2018 *(pending local verification)*
- **Granularity:** One row per order line item (`Order Item Id`)

*(Note: No local EDA has been run yet. No actual summary statistics, percentages, or business findings are recorded here.)*

---

## 4. Reference Dictionary of the 53 Reported Columns

Column names below reflect the published schema of `DataCoSupplyChainDataset.csv` and should be cross-checked against `DescriptionDataCoSupplyChain.csv` once downloaded.

### A. Transaction, Sales & Profitability
| # | Column Name | Description |
|---|---|---|
| 1 | `Type` | Payment method used for the transaction (e.g., DEBIT, TRANSFER, PAYMENT, CASH). |
| 4 | `Benefit per order` | Earnings/profit per order. |
| 5 | `Sales per customer` | Total sales amount per customer order. |
| 32 | `Order Item Discount` | Monetary discount applied to the line item. |
| 33 | `Order Item Discount Rate` | Percentage/rate of discount applied to the line item. |
| 35 | `Order Item Product Price` | Unit catalog price of the ordered item. |
| 36 | `Order Item Profit Ratio` | Profit margin ratio for the line item. |
| 37 | `Order Item Quantity` | Quantity of units ordered for the line item. |
| 38 | `Sales` | Line-item sales value before discounts. |
| 39 | `Order Item Total` | Total line-item value after discounts. |
| 40 | `Order Profit Per Order` | Profit calculated at the order level. |

### B. Shipping & Delivery Performance
| # | Column Name | Description |
|---|---|---|
| 2 | `Days for shipping (real)` | Actual days taken to ship the order. |
| 3 | `Days for shipment (scheduled)` | Scheduled/promised days for shipment. |
| 6 | `Delivery Status` | Delivery performance classification (e.g., Advance shipping, On time, Late delivery, Shipping canceled). |
| 7 | `Late_delivery_risk` | Binary target flag indicating late delivery risk (`0` = No, `1` = Yes). |
| 52 | `shipping date (DateOrders)` | Timestamp when the order shipped. |
| 53 | `Shipping Mode` | Selected shipping class (e.g., Standard Class, First Class, Second Class, Same Day). |

### C. Order & Fulfillment Destination
| # | Column Name | Description |
|---|---|---|
| 25 | `Market` | Global market region (e.g., Pacific Asia, Europe, LATAM, etc.). |
| 26 | `Order City` | Destination city for the order. |
| 27 | `Order Country` | Destination country for the order. |
| 28 | `Order Customer Id` | Customer ID associated with the order. |
| 29 | `order date (DateOrders)` | Timestamp when the order was placed. |
| 30 | `Order Id` | Unique order identifier. |
| 31 | `Order Item Cardprod Id` | Product card identifier referenced by the order item. |
| 34 | `Order Item Id` | Unique identifier for each line item in an order. |
| 41 | `Order Region` | Geographic sub-region of the order destination. |
| 42 | `Order State` | Destination state or province. |
| 43 | `Order Status` | Workflow status (e.g., COMPLETE, PENDING, PROCESSING, SUSPECTED_FRAUD, etc.). |
| 44 | `Order Zipcode` | Destination postal code *(reported to have significant missing values in public builds)*. |

### D. Product, Category & Department Catalog
| # | Column Name | Description |
|---|---|---|
| 8 | `Category Id` | Product category identifier. |
| 9 | `Category Name` | Product category name. |
| 21 | `Department Id` | Store department identifier. |
| 22 | `Department Name` | Store department name. |
| 45 | `Product Card Id` | Master product card identifier. |
| 46 | `Product Category Id` | Secondary reference to product category identifier. |
| 47 | `Product Description` | Text description of the product *(reported to be completely empty/null in public builds)*. |
| 48 | `Product Image` | URL/path pointing to product image. |
| 49 | `Product Name` | Product name. |
| 50 | `Product Price` | Standard listed product price. |
| 51 | `Product Status` | Product status flag *(reported to be constant `0` in public builds)*. |

### E. Customer Information & Location
| # | Column Name | Description |
|---|---|---|
| 10 | `Customer City` | Customer city. |
| 11 | `Customer Country` | Customer country. |
| 12 | `Customer Email` | Customer email *(reported as masked in public builds)*. |
| 13 | `Customer Fname` | Customer first name. |
| 14 | `Customer Id` | Unique customer identifier. |
| 15 | `Customer Lname` | Customer last name. |
| 16 | `Customer Password` | Customer password field *(reported as masked in public builds)*. |
| 17 | `Customer Segment` | Customer tier (e.g., Consumer, Corporate, Home Office). |
| 18 | `Customer State` | Customer state or province. |
| 19 | `Customer Street` | Customer street address. |
| 20 | `Customer Zipcode` | Customer postal code. |
| 23 | `Latitude` | Latitude coordinate associated with customer location. |
| 24 | `Longitude` | Longitude coordinate associated with customer location. |

---

## 5. Known Scope Limitations & Data Gaps

> **Important Analytical Caveat:** Do **not** assume or fabricate supplier or inventory metrics from this dataset.

### Missing: Supplier-Level Data
The DataCo dataset contains **no supplier/vendor attributes**, such as:
- Supplier ID or supplier name
- Purchase orders or procurement cost per unit
- Supplier lead times or promised-vs-actual vendor delivery times
- Defect rates, return rates by vendor, or vendor quality scores
- Minimum Order Quantity (MOQ) or contract terms

**Implication:** Supplier scorecards and procurement optimization require a separate, verified public supplier dataset.

### Missing: Actual Inventory-Level Data
The DataCo dataset contains **no warehouse or stock-level attributes**, such as:
- On-hand inventory quantity / beginning and ending stock
- Warehouse or fulfillment center IDs and storage capacity
- Reorder points, safety stock, or stockout/backorder logs
- Inventory holding/carrying cost and warehouse utilization
- True inventory turnover or Days Inventory Outstanding (DIO)

**Implication:** Inventory optimization (EOQ, safety stock, stockout analysis) requires a separate, verified public inventory dataset.

### Known Redundancy & Quality Items to Verify in Stage 2
Published builds commonly report:
- Potentially redundant columns (e.g., `Benefit per order` vs. `Order Profit Per Order`, `Sales per customer` vs. `Order Item Total`, `Product Card Id` vs. `Order Item Cardprod Id`, `Category Id` vs. `Product Category Id`).
- Masked or non-informative columns (`Customer Email`, `Customer Password`, `Product Description`, `Product Status`).
- Potential non-UTF-8 characters (often requiring `latin-1` / `ISO-8859-1` decoding verification).
- Sparse geographic fields (e.g., `Order Zipcode`).

Each of these will be checked empirically against the actual downloaded files in Stage 2.

---

## 6. Raw Data Handling Policy

1. **Read-Only Raw Storage:** Never edit, overwrite, or re-save files inside `data/raw/`.
2. **Reproducible Processing:** All cleaning, type casting, deduplication, and feature engineering outputs must be written to `data/processed/`.
3. **Transformation Validation:** Log and verify row counts, null counts, duplicate counts, primary key uniqueness, and numeric totals before and after every transformation.
4. **Version Control:** Large raw and processed data files are excluded from Git via `.gitignore` to keep the portfolio repository lightweight.
