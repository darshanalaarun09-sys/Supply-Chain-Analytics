# Stage 2: Cleaning Decisions & Validation Log

**Project:** Supply Chain Analytics & Optimization  
**Pipeline Script:** [scripts/data_cleaning.py](../scripts/data_cleaning.py)  
**Assessment Notebook:** [notebooks/01_data_quality_assessment.ipynb](../notebooks/01_data_quality_assessment.ipynb)

Every transformation below is reproducible, empirically justified, and validated against the unmodified raw source (`data/raw/DataCoSupplyChainDataset.csv`).

---

## 1. Before-and-After Summary

| Metric | Raw Dataset | Cleaned Analytical Dataset |
|---|---:|---:|
| **File Path** | `data/raw/DataCoSupplyChainDataset.csv` | `data/processed/supply_chain_cleaned.csv` |
| **Encoding** | `cp1252` (Windows-1252) | `utf-8` |
| **File Size** | 91.47 MB (95,910,149 bytes) | 63.61 MB (66,701,739 bytes) |
| **Row Count** | **180,519** | **180,519** *(0 rows removed)* |
| **Column Count** | **53** | **39** *(14 columns excluded)* |
| **New Nulls Introduced** | — | **0** *(verified across all 39 retained columns)* |
| **Reopen Verification** | — | **Passed** (`shape`, dates, PII exclusion) |
| **Raw File SHA-256** | `fa6d022ed437155e...f8480aa6` | **Unchanged** (identical pre/post checksum) |

---

## 2. Decisions Applied

### A. Encoding Conversion (`cp1252` → `utf-8`)
- **Justification:** Strict UTF-8 decoding fails on byte `0xE1`, while `cp1252` decodes 100% cleanly and correctly renders 20 Windows-1252 characters (`Š`, `Ž`, `’`) that `latin-1` turns into control codes. Exporting in `utf-8` guarantees cross-tool compatibility with SQL, Excel, and Power BI.

### B. Columns Excluded (14 Total)

#### 1. Privacy / Direct PII & Credentials (5 columns)
| Column Excluded | Reason |
|---|---|
| `Customer Password` | Credential field (masked constant, 1 unique value) — must never appear in analytical exports. |
| `Customer Email` | Direct personal identifier (masked constant, 1 unique value). |
| `Customer Fname` | Direct personal identifier. |
| `Customer Lname` | Direct personal identifier (also contained 8 nulls). |
| `Customer Street` | Street-level personal address. |

*(Pseudonymous analytical key `Customer Id` and coarse geographic fields `Customer City`, `Customer State`, `Customer Country`, `Customer Zipcode`, `Latitude`, `Longitude` are retained for segmentation and mapping.)*

#### 2. Non-Informative Columns (3 columns)
| Column Excluded | Reason |
|---|---|
| `Product Description` | 100.00% null (180,519 / 180,519 missing). |
| `Product Status` | Constant value `0` across all 180,519 rows (zero variance). |
| `Product Image` | External image URL string; not used in numerical/KPI analysis. |

#### 3. Exact Redundant Duplicate Columns (6 columns — `max_abs_diff = 0.0`)
| Column Excluded | Canonical Column Retained | Reason |
|---|---|---|
| `Order Profit Per Order` | `Benefit per order` | Identical across all 180,519 rows. |
| `Sales per customer` | `Order Item Total` | Identical across all 180,519 rows; `Order Item Total` more accurately reflects line-item granularity. |
| `Product Category Id` | `Category Id` | Identical across all 180,519 rows. |
| `Order Item Cardprod Id` | `Product Card Id` | Identical across all 180,519 rows. |
| `Order Customer Id` | `Customer Id` | Identical across all 180,519 rows. |
| `Order Item Product Price` | `Product Price` | Identical across all 180,519 rows. |

### C. Datetime Standardization
- Converted `order date (DateOrders)` and `shipping date (DateOrders)` to `datetime64` (exported in ISO-8601 `YYYY-MM-DD HH:MM:SS` format).
- **Validation:** 0 parse errors, 0 `NaT` values, and 100% consistency with `Days for shipping (real)`.

### D. Text Whitespace Normalization
- Trimmed leading/trailing whitespace and collapsed repeated internal spaces in retained text columns.
- **Cells modified (cardinality preserved identically in every column):**
  - `Order Region`: **17,925** cells (23 → 23 unique values; fixed `'West of USA '`, `'US Center '`, `'South of  USA '`)
  - `Product Name`: **1,774** cells (118 → 118 unique values)
  - `Category Name`: **1,543** cells (50 → 50 unique values)
  - `Department Name`: **362** cells (11 → 11 unique values)

### E. Zip Code Type Cleanup
- Converted `Customer Zipcode` and `Order Zipcode` from `float64` (caused by nulls) to nullable `Int64`, removing extraneous `.0` suffixes without changing null counts (`3` and `155,679` respectively).

---

## 3. Items Intentionally NOT Modified (Documented Only)

| Issue | Reason Retained As-Is |
|---|---|
| **All 180,519 rows** | Zero exact duplicates exist; repeated `(Order Id, Product Card Id)` lines have distinct item IDs, quantities, discounts, and profits. |
| **Statistical outliers & negative profits** | Represent genuine premium items and loss-making line items (33,784 rows with negative `Benefit per order` across all order statuses). Flagged in `outlier_analysis.csv`. |
| **`Order Zipcode` nulls (86.24%)** | Preserves 24,840 valid US postal codes without inventing missing values. |
| **`Customer Zipcode` nulls (3 rows)** | Left null rather than fabricating postal codes. |
| **`Order Item Discount Rate = 0.06` rounding quirk (10,029 rows)** | Upstream rounding artifact; source dollar discounts and rates are preserved unaltered. |
| **`'Electronics'` mapped to 2 `Category Id`s (`37`, `13`)** | Source catalog structure; preserved pending product/department review in later stages. |
| **Literal `?` characters in `Order City` / `Order State`** | Pre-existing upstream export artifact in raw file; preserved rather than guessing names. |
| **`Customer Country = 'EE. UU.'`** | Valid Spanish-localized label for USA in source data; preserved to avoid mutating source categories without explicit mapping rules. |
| **Original column names** | Preserved as-is for traceability against the Mendeley data dictionary. SQL table/view aliases can standardize to `snake_case` in Stage 3+. |
| **Zip code leading zeros (`< 10000`)** | Stored losslessly as nullable `Int64`; apply 5-digit zero-padding in presentation layers (SQL/Excel/Power BI) where appropriate. |
