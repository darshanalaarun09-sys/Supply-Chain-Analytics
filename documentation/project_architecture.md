# Project Architecture — Supply Chain Analytics & Optimization

This document provides the end-to-end, editable **Mermaid** architecture diagram for the **Supply Chain Analytics & Optimization** project, mapping every actual data asset, script, notebook, database, workbook, Power BI artifact, report, and technology currently in this repository.

> **Scope Note:** Only tools, datasets, and deliverables actually present in this project are shown. No supplier, inventory/warehouse, COGS, or return-reason data sources exist in the primary DataCo dataset.

---

## End-to-End Architecture Diagram (Editable Mermaid)

```mermaid
flowchart TD
    S0["Stage 1: DataCo Raw Dataset (Read-Only)\nDataCoSupplyChainDataset.csv (180,519 x 53, cp1252)\nDescriptionDataCoSupplyChain.csv (52 rows)\nSource: Mendeley Data (CC BY 4.0)"]

    S1["Stage 2: Python Data Cleaning & Quality Assessment\nTech: Python 3.12, Pandas, NumPy, Matplotlib, Seaborn, Jupyter\nScript: scripts/data_cleaning.py\nNotebook: notebooks/01_data_quality_assessment.ipynb"]

    C1[("Cleaned Analytical Dataset\ndata/processed/supply_chain_cleaned.csv\n180,519 rows x 39 cols | UTF-8 | 0 PII")]

    S2["Stage 3: Exploratory Data Analysis (EDA)\nTech: Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter\nScript: scripts/eda_analysis.py\nNotebook: notebooks/02_exploratory_data_analysis.ipynb"]

    S3["Stage 4: SQL Analysis (SQLite 3)\nTech: Python, SQLite 3, SQL (CTEs, Window Functions, JOINs)\nSetup: sql/01_database_setup.py\nScripts: sql/02_*.sql .. sql/08_*.sql (39 queries)"]

    DB[("SQLite Database\ndata/processed/supply_chain.db\n108.09 MB | 180,519 rows | 11 indexes")]

    S4["Stage 5: Excel Analytics & Interactive Dashboard\nTech: Microsoft Excel, OpenPyXL, PowerShell Excel COM\nScripts: scripts/build_excel_workbook.py + enhance_excel_com.ps1\nOutput: excel/Supply_Chain_Analytics.xlsx (8 sheets, PivotTable, 4 Slicers)"]

    S5["Stage 6: Power BI Data Model & Dashboard\nTech: Power BI Desktop (PBIP/TMDL/PBIR), Power Query M, DAX\nModel: Fact_OrderItems + 4 Dimensions + _Measures (39 measures)\nReport: powerbi/Supply_Chain_Analytics.pbip (7 pages, 97 visuals)"]

    S6["Business Insights & Recommendations\nDeliverables: documentation/business_recommendations.md\ndocumentation/eda_business_insights.md\nREADME.md Executive Summary"]

    OUT_S1["Stage 2 Outputs\ndata/reports/missing_values, duplicate, outlier CSVs\nimages/stage2_*.png (3 charts)\ndocumentation/data_quality_report.md\ndocumentation/cleaning_decisions.md"]

    OUT_S2["Stage 3 Outputs\ndata/reports/ (6 analytical CSVs)\nimages/stage3/01..11_*.png (11 charts)\ndocumentation/eda_methodology.md"]

    OUT_S3["Stage 4 Outputs\ndata/reports/sql_validation_results.csv (33/33 MATCH)\ndata/reports/sql_business_results/ (39 CSVs)\ndocumentation/sql_analysis_report.md & data_dictionary.md"]

    OUT_S4["Stage 5 Outputs\nimages/stage5/ (3 preview PNGs)\ndocumentation/excel_dashboard_documentation.md\ndocumentation/excel_kpi_definitions.md"]

    OUT_S5["Stage 6 Outputs\npowerbi/Supply_Chain_Theme.json\nimages/stage6/ (7 page preview PNGs)\ndocumentation/powerbi_*.md & stage6_kpi_reconciliation.md"]

    S0 --> S1
    S1 --> C1
    S1 -.-> OUT_S1

    C1 --> S2
    S2 -.-> OUT_S2

    C1 --> S3
    S3 --> DB
    S3 -.-> OUT_S3

    C1 --> S4
    OUT_S3 --> S4
    S4 -.-> OUT_S4

    C1 -->|"p_DataFolderPath"| S5
    S5 -.-> OUT_S5

    S2 --> S6
    S3 --> S6
    S4 --> S6
    S5 --> S6
```

---

## Stage-by-Stage Technology & Output Matrix

| Stage | Process | Technologies Used | Primary Artifacts & Outputs |
|---|---|---|---|
| **Stage 1** | Raw Data Acquisition & Setup | Mendeley Data CSVs, Markdown, Git (`.gitignore`), Python `venv` | `data/raw/DataCoSupplyChainDataset.csv` (`91.47 MB`), `DescriptionDataCoSupplyChain.csv`, `documentation/dataset_info.md`, `dataset_verification_report.md`, `requirements.txt` |
| **Stage 2** | Python Data Cleaning & QA | Python 3.12, Pandas, NumPy, Matplotlib, Seaborn, Jupyter | `scripts/data_cleaning.py`, `notebooks/01_data_quality_assessment.ipynb`, `data/processed/supply_chain_cleaned.csv` (`63.61 MB`), 3 QA CSVs, 3 charts (`images/stage2_*.png`), `data_quality_report.md`, `cleaning_decisions.md` |
| **Stage 3** | Exploratory Data Analysis | Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter | `scripts/eda_analysis.py`, `notebooks/02_exploratory_data_analysis.ipynb`, 6 analytical CSVs (`data/reports/`), 11 charts (`images/stage3/`), `eda_methodology.md`, `eda_business_insights.md` |
| **Stage 4** | SQL Analysis (SQLite) | Python (`sqlite3`), SQLite 3, SQL | `sql/01_database_setup.py`, `sql/02`–`08_*.sql` (39 queries), `data/processed/supply_chain.db` (`108.09 MB`, 11 indexes), `sql_validation_results.csv`, 39 CSVs (`data/reports/sql_business_results/`), `sql_data_dictionary.md`, `sql_analysis_report.md` |
| **Stage 5** | Excel Analytics & Dashboard | Python (`openpyxl`), PowerShell (Excel COM), Microsoft Excel | `scripts/build_excel_workbook.py`, `scripts/enhance_excel_com.ps1`, `excel/Supply_Chain_Analytics.xlsx` (`66.68 MB`, 8 sheets, `tbl_SupplyChain`, PivotTable, PivotChart, 4 Slicers, 24 charts), 3 preview PNGs (`images/stage5/`), `excel_dashboard_documentation.md`, `excel_kpi_definitions.md` |
| **Stage 6** | Power BI Data Model & Dashboard | Power BI Desktop (`2.161.851.0`, PBIP/TMDL/PBIR), Power Query M, DAX, Python (preview scripts) | `powerbi/Supply_Chain_Analytics.pbip`, Star Schema SemanticModel (`Fact_OrderItems`, `Dim_Date`, `Dim_Product`, `Dim_Customer`, `Dim_Region`, `_Measures` with 39 measures), 7-page PBIR Report (97 visuals), `Supply_Chain_Theme.json`, 7 preview PNGs (`images/stage6/`), `powerbi_dashboard_documentation.md`, `powerbi_dax_measures.md`, `powerbi_troubleshooting_report.md`, `stage6_kpi_reconciliation.md` |
| **Synthesis** | Business Insights & Recommendations | Markdown | `documentation/business_recommendations.md`, `README.md` (`Business Recommendations` summary) |

---

## Architecture & Data Governance Principles

1. **Read-Only Source Preservation:** `data/raw/` CSVs are never modified (verified by SHA-256 checksum).
2. **Single Source of Analytical Truth:** All downstream stages (EDA, SQLite, Excel `Data` table, and Power BI via `p_DataFolderPath`) consume the same validated `data/processed/supply_chain_cleaned.csv` (`180,519` rows × `39` columns, `0` PII).
3. **Cross-Stage KPI Reconciliation:** Core KPIs match identically across Stage 3 (Python) and Stage 4 (SQLite: `33/33` `MATCH`), Stage 5 (Excel: `0` formula errors), and Stage 6 static DAX/PBIR definitions (`133/133` bindings valid; live Power BI Desktop UI check documented in `stage6_kpi_reconciliation.md`).
4. **Order vs. Line-Item Granularity:** Unique orders (`65,752`) are always distinguished from order line items (`180,519`) across SQL (`COUNT(DISTINCT "Order Id")`), Excel (`Is First Order Line`), and DAX (`DISTINCTCOUNT(Fact_OrderItems[Order Id])`).
5. **Known Data Boundaries:** `2018` is partial-year (**January only**), Markets exhibit rolling monthly coverage, and **supplier / inventory / COGS / return-reason** fields are absent from the DataCo dataset.
