# Dataset Availability Verification Report

**Stage:** Stage 1 → Pre-Stage 2 Availability Check  
**Scope:** Read-only file, schema, encoding, delimiter, and dictionary verification.  
**Data Integrity Status:** Original raw files were **not modified**, **no cleaning/transformation** was performed, and **no processed datasets** were created.

---

## 1. Files Found in `data/raw/`

| Filename | Present | Size (Bytes) | Size (MB) | Last Modified (Local) | Role |
|---|---|---|---|---|---|
| `DataCoSupplyChainDataset.csv` | Yes | 95,910,149 | 91.47 MB | 2026-12-30 09:20:47 | Primary structured dataset |
| `DescriptionDataCoSupplyChain.csv` | Yes | 3,444 | < 0.01 MB | 2026-12-30 09:20:27 | Official data dictionary |
| `tokenized_access_logs.csv` | No *(optional)* | — | — | — | Optional clickstream / web access logs |

*(Note: `.gitkeep` is also present in `data/raw/` as a 45-byte Git folder placeholder.)*

---

## 2. Primary Dataset Verification (`DataCoSupplyChainDataset.csv`)

| Check | Verified Result |
|---|---|
| **Can be opened & parsed?** | **Yes** (parsed end-to-end with 0 malformed rows and 0 rows with mismatched field counts) |
| **Actual Data Row Count** | **180,519** rows (excluding header row) |
| **Actual Column Count** | **53** columns |
| **Delimiter** | Comma (`,`) — 52 commas in header line; 0 semicolons, tabs, or pipes |
| **Encoding** | **Non-UTF-8 single-byte encoding (`Windows-1252` / `cp1252` candidate; `ISO-8859-1` also decodes without error)** |
| **Strict UTF-8 Valid?** | **No** — failed at byte index 685 with byte `0xE1` |
| **Non-ASCII Byte Distribution** | **91,569** total non-ASCII bytes (first approx. line 3): **91,549** in `0xA0–0xFF` and **20** in `0x80–0x9F` (Windows-1252 specific range) |
| **Line Endings (first 4 KB)** | CRLF (`\r\n`: 7, LF-only: 0) |
| **First 4 Bytes (Hex)** | `54 79 70 65` (ASCII `"Type"`, no BOM) |

> **Recommendation for Stage 2:** Inspect the 20 bytes in `0x80–0x9F` using Python before committing to `encoding="cp1252"` vs. `encoding="latin-1"`.

---

## 3. All 53 Verified Column Names (`DataCoSupplyChainDataset.csv`)

| # | Column Name | # | Column Name |
|---|---|---|---|
| 1 | `Type` | 28 | `Order Customer Id` |
| 2 | `Days for shipping (real)` | 29 | `order date (DateOrders)` |
| 3 | `Days for shipment (scheduled)` | 30 | `Order Id` |
| 4 | `Benefit per order` | 31 | `Order Item Cardprod Id` |
| 5 | `Sales per customer` | 32 | `Order Item Discount` |
| 6 | `Delivery Status` | 33 | `Order Item Discount Rate` |
| 7 | `Late_delivery_risk` | 34 | `Order Item Id` |
| 8 | `Category Id` | 35 | `Order Item Product Price` |
| 9 | `Category Name` | 36 | `Order Item Profit Ratio` |
| 10 | `Customer City` | 37 | `Order Item Quantity` |
| 11 | `Customer Country` | 38 | `Sales` |
| 12 | `Customer Email` | 39 | `Order Item Total` |
| 13 | `Customer Fname` | 40 | `Order Profit Per Order` |
| 14 | `Customer Id` | 41 | `Order Region` |
| 15 | `Customer Lname` | 42 | `Order State` |
| 16 | `Customer Password` | 43 | `Order Status` |
| 17 | `Customer Segment` | 44 | `Order Zipcode` |
| 18 | `Customer State` | 45 | `Product Card Id` |
| 19 | `Customer Street` | 46 | `Product Category Id` |
| 20 | `Customer Zipcode` | 47 | `Product Description` |
| 21 | `Department Id` | 48 | `Product Image` |
| 22 | `Department Name` | 49 | `Product Name` |
| 23 | `Latitude` | 50 | `Product Price` |
| 24 | `Longitude` | 51 | `Product Status` |
| 25 | `Market` | 52 | `shipping date (DateOrders)` |
| 26 | `Order City` | 53 | `Shipping Mode` |
| 27 | `Order Country` | | |

---

## 4. Data Dictionary Verification (`DescriptionDataCoSupplyChain.csv`)

| Check | Verified Result |
|---|---|
| **Exists?** | **Yes** (`3,444` bytes) |
| **Can be opened & parsed?** | **Yes** (0 malformed rows, 0 mismatched field counts) |
| **Encoding** | **Valid strict UTF-8 / pure ASCII** (0 non-ASCII bytes; first 4 bytes `46 49 45 4C` = `"FIEL"`, no BOM) |
| **Delimiter** | Comma (`,`) |
| **Columns** | 2 (`FIELDS`, `DESCRIPTION`) |
| **Data Row Count** | **52** rows (53 physical lines including header) |

### Dictionary-to-Dataset Discrepancies Observed
- **Missing entry in dictionary:** `Order Zipcode` is present in `DataCoSupplyChainDataset.csv` (column #44) but has **no entry** in `DescriptionDataCoSupplyChain.csv`.
- **Trailing whitespace in `FIELDS`:** 5 dictionary entries have trailing spaces (`Days for shipping (real)     `, `Late_delivery_risk `, `Order Item Discount Rate     `, `Order Item Product Price     `, `Order Item Total  `).
- **Capitalization + trailing whitespace mismatch:** Dictionary lists `Shipping date (DateOrders)   ` (capital `S`), whereas the dataset header is `shipping date (DateOrders)` (lowercase `s`).

---

## 5. Readiness Summary

- **Required files present:** Both `DataCoSupplyChainDataset.csv` and `DescriptionDataCoSupplyChain.csv` are verified readable and structurally intact.
- **Optional file missing:** `tokenized_access_logs.csv` is not present (not required for core structured order/delivery/sales analysis).
- **Environment note:** `C:\Windows\py.exe` is available on the system; the `python` command in PATH points to the WindowsApps alias rather than an active interpreter. Stage 2 setup should configure `.venv` with the installed Python version via `py`.
- **Status:** **Ready for Stage 2** pending user approval.
