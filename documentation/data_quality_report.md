# Stage 2: Data Quality Assessment Report

**Project:** Supply Chain Analytics & Optimization  
**Source File:** `data/raw/DataCoSupplyChainDataset.csv` *(read-only, untouched)*  
**Source SHA-256 (Verified Before & After):** `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6`  
**Source Size:** 95,910,149 bytes (91.47 MB)  
**Source Dimensions:** 180,519 rows × 53 columns  
**Cleaned Analytical Output:** `data/processed/supply_chain_cleaned.csv` (180,519 rows × 39 columns, 63.61 MB, UTF-8)

---

## 1. Encoding Investigation

| Encoding Tested | Strict Decode Result | Notes |
|---|---|---|
| `utf-8` | **Failed** | `'utf-8' codec can't decode byte 0xe1 in position 1709: invalid continuation byte` |
| `cp1252` | **Succeeded (Selected)** | Decodes all 95,910,149 bytes cleanly with zero errors; maps Windows-1252 bytes accurately |
| `latin-1` | Decodes without error *(not selected)* | Misinterprets the 20 bytes in `0x80–0x9F` as invisible C1 control codes (`<CONTROL>`) |

**Non-ASCII Byte Breakdown (91,569 total bytes across 28 distinct byte values):**
- **`0xA0–0xFF` (91,549 bytes across 25 values):** Standard accented Latin characters (top occurrences: `í`, `á`, `é`, `ú`, `ó`, `ñ`, `ã`, `ü`, `Á`, `ç`).
- **`0x80–0x9F` (20 bytes across 3 values — Windows-1252 specific):**
  - `0x8A` (8× in `Order State`): `cp1252` → **`Š`** (`LATIN CAPITAL LETTER S WITH CARON`, e.g., `'Šiauliai'`) vs. `latin-1` → `\x8a` (`<CONTROL>`)
  - `0x8E` (5× in `Order State`): `cp1252` → **`Ž`** (`LATIN CAPITAL LETTER Z WITH CARON`, e.g., `'Žilina'`) vs. `latin-1` → `\x8e` (`<CONTROL>`)
  - `0x92` (7× in `Order City`): `cp1252` → **`’`** (`RIGHT SINGLE QUOTATION MARK`, e.g., `'Cox’s B?z?r'`) vs. `latin-1` → `\x92` (`<CONTROL>`)

**Non-ASCII Cell Distribution:** `Order Country` (37,430 cells), `Order State` (35,310 cells), `Order City` (15,208 cells).

> **Upstream Artifact Noted:** Literal ASCII `?` characters already appear in the original raw file independent of encoding (`Order City`: 130 rows across 6 unique values; `Order State`: 293 rows across 6 unique values; `Order Country`: 0 rows). They are preserved as-is without inventing replacements.

**Selected Encoding:** Read raw input as `cp1252`; export cleaned analytical CSV as `utf-8`.

---

## 2. Missing Value & Whitespace Summary

Full column-level table: [data/reports/missing_values_report.csv](../data/reports/missing_values_report.csv)  
Visual summary: [images/stage2_missing_values.png](../images/stage2_missing_values.png)

### Columns with Null Values (4 of 53 columns; 0 blank/empty strings)
| Column | Missing Count | Missing % | Action |
|---|---:|---:|---|
| `Product Description` | 180,519 | 100.0000% | Dropped (zero information) |
| `Order Zipcode` | 155,679 | 86.2397% | Retained & flagged as sparse (24,840 populated US zip codes) |
| `Customer Lname` | 8 | 0.0044% | Dropped (Privacy / PII) |
| `Customer Zipcode` | 3 | 0.0017% | Retained unimputed |

*(All other 49 columns have 0 missing values and 0 blank strings.)*

### Analytical Columns with Whitespace Issues (Normalized in Cleaning)
| Column | Cells Normalized | Notes |
|---|---:|---|
| `Order Region` | 17,925 | Trailing/double spaces: `'West of USA '`, `'US Center '`, `'South of  USA '` |
| `Product Name` | 1,774 | Trailing spaces (e.g., `'DVDs '`, `'Smart watch '`, `'Sports Books '`, `'Toys '`) |
| `Category Name` | 1,543 | Trailing and internal extra spaces (e.g., `'Baby '`, `'Books '`, `'CDs '`, `'Cameras '`) |
| `Department Name` | 362 | Trailing space (`'Health and Beauty '`) |

*(Additionally, `Customer Street` had 1,829 cells and `Product Image` had 886 cells with edge whitespace; both columns were excluded from the analytical export.)*

---

## 3. Duplicate & Business Key Analysis

Full table: [data/reports/duplicate_analysis.csv](../data/reports/duplicate_analysis.csv)

| Check | Unique Combinations | Extra Duplicate Rows | Interpretation |
|---|---:|---:|---|
| All 53 columns (exact full row) | 180,519 | **0** | No exact duplicate records |
| All 48 non-PII columns | 180,519 | **0** | No duplicate analytical records |
| All 52 columns excluding `Order Item Id` | 180,519 | **0** | No identical payloads under different item IDs |
| `Order Item Id` | 180,519 | **0** | Valid line-item primary key |
| `Order Id + Order Item Id` | 180,519 | **0** | Valid composite key |
| `Order Id` | 65,752 | 114,767 | Expected 1-to-many multi-item orders |
| `Order Id + Product Card Id` | 159,763 | 20,756 | Separate line items for same product inside an order (distinct qty/discount/profit) |
| `Order Id + Product Card Id + Qty + Discount + Price` | 180,519 | **0** | Confirms **0** accidental duplicate order lines |
| `Customer Id` | 20,652 | 159,867 | Expected repeat orders/items per customer |

**Records deleted:** **0** (all 180,519 records retained).

---

## 4. Data Type, Date & Redundancy Validation

### Datetime Validation
| Column | Parse Errors (`NaT`) | Raw Nulls | Min Timestamp | Max Timestamp |
|---|---:|---:|---|---|
| `order date (DateOrders)` | **0** | 0 | `2015-01-01 00:00:00` | `2018-01-31 23:38:00` |
| `shipping date (DateOrders)` | **0** | 0 | `2015-01-03 00:00:00` | `2018-02-06 22:14:00` |

- `shipping date < order date`: **0 rows**
- `shipping date == order date`: **0 rows**
- Calendar day difference `(date(shipping) - date(order))` equals `Days for shipping (real)`: **180,519 / 180,519 (100.00%)**

### Exact Redundant Column Pairs (`max_abs_diff = 0.00000000` across all 180,519 rows)
- `Benefit per order` == `Order Profit Per Order`
- `Sales per customer` == `Order Item Total`
- `Category Id` == `Product Category Id`
- `Product Card Id` == `Order Item Cardprod Id`
- `Customer Id` == `Order Customer Id`
- `Order Item Product Price` == `Product Price`

### Notable Schema & Calculation Quirks (Documented, Not Altered)
1. **Category Mapping (`51` IDs vs. `50` Names):** `'Electronics'` maps to two distinct `Category Id`s: `37` (2,029 rows) and `13` (1,127 rows). Do not merge blindly without checking department hierarchy.
2. **Discount Rate Rounding (`10,029` rows):** All 10,029 rows where `|Order Item Discount - (Sales × Order Item Discount Rate)| > 0.02` carry `Order Item Discount Rate = 0.06` (consistent with an upstream rate such as `~0.055` rounded to 2 decimal places). Source values are preserved untouched.
3. **Zip Code Leading Zeros:** Non-null zip codes are pure integers (`Customer Zipcode`: 603–99205; `Order Zipcode`: 1040–99301) — Puerto Rico/Northeast US codes `< 10000` lost leading zeros in the source CSV. Stored as nullable `Int64` to preserve lossless values; zero-padding to 5 digits can be applied in presentation layers (SQL/Excel/Power BI).
4. **Geographic Coordinates:** `Latitude` (`-33.9376` to `48.7819`) and `Longitude` (`-158.0260` to `115.2631`) have **0** out-of-bounds values.
5. **Constant Flag:** `Product Status` equals `0` on all 180,519 rows.
6. **`Customer Country` Label:** Uses `'EE. UU.'` (61.57%) and `'Puerto Rico'` (38.43%). Preserved faithfully; label standardization can be decided at the reporting layer if desired.

---

## 5. Categorical Validation Summary

Visual summary: [images/stage2_category_distributions.png](../images/stage2_category_distributions.png)

- **`Delivery Status` (4 values):** `Late delivery` (98,977 / 54.83%), `Advance shipping` (41,592 / 23.04%), `Shipping on time` (32,196 / 17.84%), `Shipping canceled` (7,754 / 4.30%).
  - `Late_delivery_risk == 1` matches `Delivery Status == 'Late delivery'` **100% identically** (98,977 rows).
  - `Shipping canceled` (7,754) equals `CANCELED` (3,692) + `SUSPECTED_FRAUD` (4,062).
- **`Order Status` (9 values):** `COMPLETE` (32.96%), `PENDING_PAYMENT` (22.07%), `PROCESSING` (12.13%), `PENDING` (11.20%), `CLOSED` (10.87%), `ON_HOLD` (5.43%), `SUSPECTED_FRAUD` (2.25%), `CANCELED` (2.05%), `PAYMENT_REVIEW` (1.05%).
- **`Shipping Mode` (4 values):** `Standard Class` (59.69%), `Second Class` (19.51%), `First Class` (15.41%), `Same Day` (5.39%).
- **`Market` (5 values):** `LATAM` (28.58%), `Europe` (27.84%), `Pacific Asia` (22.86%), `USCA` (14.29%), `Africa` (6.43%).
- **`Order Region` (23 values):** Clean after trimming/collapsing whitespace (cardinality unchanged: 23 → 23).
- **`Customer Segment` (3 values):** `Consumer` (51.80%), `Corporate` (30.35%), `Home Office` (17.85%).

---

## 6. Outlier Investigation (IQR Method — Flagged Only)

Full table: [data/reports/outlier_analysis.csv](../data/reports/outlier_analysis.csv)  
Visual summary: [images/stage2_outlier_boxplots.png](../images/stage2_outlier_boxplots.png)

| Column | Min | Median | Mean | Q3 | Max | IQR Outliers (1.5×) | % | Extreme (3×) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Sales` | 9.99 | 199.92 | 203.77 | 299.95 | 1,999.99 | 488 | 0.27% | 467 |
| `Order Item Quantity` | 1.00 | 1.00 | 2.13 | 3.00 | 5.00 | 0 | 0.00% | 0 |
| `Order Item Discount` | 0.00 | 14.00 | 20.66 | 29.99 | 500.00 | 7,537 | 4.18% | 546 |
| `Order Item Discount Rate` | 0.00 | 0.10 | 0.10 | 0.16 | 0.25 | 0 | 0.00% | 0 |
| `Order Item Profit Ratio` | -2.75 | 0.27 | 0.12 | 0.36 | 0.50 | 17,300 | 9.58% | 10,003 |
| `Order Item Total` | 7.49 | 163.99 | 183.11 | 247.40 | 1,939.99 | 1,943 | 1.08% | 467 |
| `Benefit per order` | -4,274.98 | 31.52 | 21.98 | 64.80 | 911.80 | 18,942 | 10.49% | 7,964 |
| `Days for shipping (real)` | 0.00 | 3.00 | 3.50 | 5.00 | 6.00 | 0 | 0.00% | 0 |
| `Days for shipment (scheduled)` | 0.00 | 4.00 | 2.93 | 4.00 | 4.00 | 0 | 0.00% | 0 |
| `Product Price` | 9.99 | 59.99 | 141.23 | 199.99 | 1,999.99 | 2,048 | 1.13% | 467 |

**Key Interpretation:** Negative profit (`Benefit per order < 0` and `Order Item Profit Ratio < 0`) occurs in **33,784 rows (18.71%)** across all 9 order statuses (including 11,079 `COMPLETE` orders). High-price/high-sale values represent valid premium catalog items. **No outliers were deleted.**

---

## 7. Privacy & Security Verification

- Direct PII / credential columns excluded from `supply_chain_cleaned.csv`: `Customer Password`, `Customer Email`, `Customer Fname`, `Customer Lname`, `Customer Street`.
- No customer credentials, emails, names, or street addresses were displayed, logged, or published in notebooks, reports, or charts.
- `data/raw/*`, `data/processed/*`, and `data/reports/*` remain excluded from Git via `.gitignore`.
