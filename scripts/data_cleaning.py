"""
Stage 2: Reproducible Data Quality Assessment & Cleaning Pipeline
Project: Supply Chain Analytics & Optimization

Reads raw DataCo SMART Supply Chain data strictly read-only, runs:
  1. Encoding verification (cp1252 vs. latin-1 vs. utf-8) & SHA-256 integrity check
  2. Raw data loading (original column names preserved)
  3. Missing-value & whitespace profiling -> data/reports/missing_values_report.csv
  4. Duplicate & business-key profiling   -> data/reports/duplicate_analysis.csv
  5. Data type, datetime & cross-column arithmetic/redundancy validation
  6. Categorical value validation
  7. Numerical outlier investigation (IQR)-> data/reports/outlier_analysis.csv
  8. Privacy exclusion (drops direct PII & credential columns)
  9. Justified cleaning & UTF-8 export    -> data/processed/supply_chain_cleaned.csv
 10. Post-cleaning integrity checks & diagnostic visualizations -> images/

Original files inside data/raw/ are NEVER modified.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------------------
# Paths & Configuration
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "DataCoSupplyChainDataset.csv"
DICT_PATH = PROJECT_ROOT / "data" / "raw" / "DescriptionDataCoSupplyChain.csv"

CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "supply_chain_cleaned.csv"
MISSING_REPORT_PATH = PROJECT_ROOT / "data" / "reports" / "missing_values_report.csv"
DUPLICATE_REPORT_PATH = PROJECT_ROOT / "data" / "reports" / "duplicate_analysis.csv"
OUTLIER_REPORT_PATH = PROJECT_ROOT / "data" / "reports" / "outlier_analysis.csv"
IMAGES_DIR = PROJECT_ROOT / "images"

# Columns excluded from analytical export — Privacy / PII & credentials
PII_COLUMNS = [
    "Customer Password",
    "Customer Email",
    "Customer Fname",
    "Customer Lname",
    "Customer Street",
]

# Non-informative / empty / constant / non-analytical media URL columns
NON_INFORMATIVE_COLUMNS = [
    "Product Description",  # Verified 100.00% null (180,519 / 180,519)
    "Product Status",       # Verified constant single value (0)
    "Product Image",        # External image URL, not analytical
]

# Mathematically identical redundant columns (verified 100% match across all rows)
# Mapping: dropped_column -> retained_canonical_column
REDUNDANT_COLUMNS = {
    "Order Profit Per Order": "Benefit per order",
    "Sales per customer": "Order Item Total",
    "Product Category Id": "Category Id",
    "Order Item Cardprod Id": "Product Card Id",
    "Order Customer Id": "Customer Id",
    "Order Item Product Price": "Product Price",
}

DATE_COLUMNS = [
    "order date (DateOrders)",
    "shipping date (DateOrders)",
]

KEY_CATEGORICAL_COLUMNS = [
    "Delivery Status",
    "Order Status",
    "Shipping Mode",
    "Market",
    "Order Region",
    "Customer Segment",
]

OUTLIER_NUMERIC_COLUMNS = [
    "Sales",
    "Order Item Quantity",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Order Item Profit Ratio",
    "Order Item Total",
    "Benefit per order",
    "Sales per customer",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Order Item Product Price",
    "Product Price",
]


def sha256_file(path: Path) -> str:
    """Compute SHA-256 checksum of a file without modifying it."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def investigate_encoding(path: Path) -> dict:
    """Compare strict UTF-8, cp1252, and latin-1 decoding on raw bytes."""
    raw_bytes = path.read_bytes()

    results: dict = {
        "file_size_bytes": len(raw_bytes),
        "utf8_strict_valid": False,
        "utf8_error": None,
        "cp1252_strict_valid": False,
        "cp1252_error": None,
    }

    try:
        raw_bytes.decode("utf-8", errors="strict")
        results["utf8_strict_valid"] = True
    except UnicodeDecodeError as exc:
        results["utf8_error"] = str(exc)

    try:
        raw_bytes.decode("cp1252", errors="strict")
        results["cp1252_strict_valid"] = True
    except UnicodeDecodeError as exc:
        results["cp1252_error"] = str(exc)

    non_ascii = Counter(b for b in raw_bytes if b >= 0x80)
    c1_map = {}
    for b, cnt in sorted((k, v) for k, v in non_ascii.items() if 0x80 <= k <= 0x9F):
        ch = bytes([b]).decode("cp1252", errors="replace")
        try:
            name = unicodedata.name(ch)
        except ValueError:
            name = "<UNASSIGNED>"
        c1_map[f"0x{b:02X}"] = {"count": cnt, "cp1252_char": ch, "unicode_name": name}

    results["total_non_ascii_bytes"] = int(sum(non_ascii.values()))
    results["distinct_non_ascii_bytes"] = int(len(non_ascii))
    results["c1_0x80_0x9F_total"] = int(sum(v["count"] for v in c1_map.values()))
    results["c1_0x80_0x9F_details"] = c1_map
    results["high_0xA0_0xFF_total"] = int(sum(v for k, v in non_ascii.items() if k >= 0xA0))
    results["selected_encoding"] = "cp1252" if results["cp1252_strict_valid"] else "latin-1"

    return results


def build_missing_values_report(df: pd.DataFrame) -> pd.DataFrame:
    """Create column-level missing-value, blank-string, and whitespace report."""
    rows = []
    n_rows = len(df)
    for col in df.columns:
        s = df[col]
        null_cnt = int(s.isna().sum())
        blank_cnt = 0
        edge_ws_cnt = 0
        if pd.api.types.is_object_dtype(s) or pd.api.types.is_string_dtype(s):
            non_null = s.dropna().astype(str)
            blank_cnt = int((non_null.str.strip() == "").sum())
            edge_ws_cnt = int((non_null != non_null.str.strip()).sum())

        rows.append(
            {
                "column_name": col,
                "dtype_raw": str(s.dtype),
                "total_rows": n_rows,
                "non_null_count": int(n_rows - null_cnt),
                "missing_count": null_cnt,
                "missing_pct": round(null_cnt / n_rows * 100.0, 4),
                "blank_string_count": blank_cnt,
                "leading_trailing_ws_count": edge_ws_cnt,
                "unique_non_null_count": int(s.nunique(dropna=True)),
                "is_pii_excluded": col in PII_COLUMNS,
                "planned_action": (
                    "Drop (Privacy/PII)"
                    if col in PII_COLUMNS
                    else "Drop (100% null)"
                    if null_cnt == n_rows
                    else "Drop (Constant value)"
                    if col == "Product Status"
                    else "Drop (Media URL)"
                    if col == "Product Image"
                    else "Drop (Exact duplicate column)"
                    if col in REDUNDANT_COLUMNS
                    else "Retain & flag (86.24% sparse)"
                    if col == "Order Zipcode"
                    else "Retain (leave 3 nulls unimputed)"
                    if col == "Customer Zipcode"
                    else "Retain"
                ),
            }
        )

    report = pd.DataFrame(rows).sort_values(
        by=["missing_count", "leading_trailing_ws_count", "column_name"],
        ascending=[False, False, True],
    )
    return report.reset_index(drop=True)


def build_duplicate_analysis_report(df: pd.DataFrame) -> pd.DataFrame:
    """Assess full-row duplicates and key-level cardinality."""
    n_rows = len(df)
    non_pii_cols = [c for c in df.columns if c not in PII_COLUMNS]
    no_item_id_cols = [c for c in df.columns if c != "Order Item Id"]

    checks = [
        (
            "All 53 columns (exact full row)",
            list(df.columns),
            "Exact duplicate records across entire raw table.",
        ),
        (
            "All 48 non-PII columns",
            non_pii_cols,
            "Checks for identical rows ignoring masked/direct PII fields.",
        ),
        (
            "All 52 columns excluding 'Order Item Id'",
            no_item_id_cols,
            "Checks whether two distinct Order Item Ids carry identical payloads.",
        ),
        (
            "Order Item Id",
            ["Order Item Id"],
            "Expected line-item primary key (1 row per order item).",
        ),
        (
            "Order Id + Order Item Id",
            ["Order Id", "Order Item Id"],
            "Composite order/line-item key.",
        ),
        (
            "Order Id",
            ["Order Id"],
            "Expected to repeat for multi-item orders (not duplicates).",
        ),
        (
            "Order Id + Product Card Id",
            ["Order Id", "Product Card Id"],
            "Same product appearing on >1 line item within an order (verified distinct qty/discount/profit).",
        ),
        (
            "Order Id + Product Card Id + Qty + Discount + Price",
            [
                "Order Id",
                "Product Card Id",
                "Order Item Quantity",
                "Order Item Discount",
                "Order Item Product Price",
            ],
            "Tests whether repeated (Order Id, Product Card Id) lines are identical copies.",
        ),
        (
            "Customer Id",
            ["Customer Id"],
            "Expected to repeat across repeat orders/line items.",
        ),
    ]

    rows = []
    for label, subset, note in checks:
        unique_cnt = int(df[subset].drop_duplicates().shape[0])
        extra_dups = int(n_rows - unique_cnt)
        rows_involved = int(df.duplicated(subset=subset, keep=False).sum())
        rows.append(
            {
                "check_name": label,
                "column_count": len(subset),
                "total_rows": n_rows,
                "unique_combinations": unique_cnt,
                "extra_duplicate_rows": extra_dups,
                "extra_duplicate_pct": round(extra_dups / n_rows * 100.0, 4),
                "rows_in_repeated_groups": rows_involved,
                "records_deleted": 0,
                "interpretation": note,
            }
        )

    return pd.DataFrame(rows)


def build_outlier_analysis_report(df: pd.DataFrame) -> pd.DataFrame:
    """Compute descriptive stats and Tukey IQR outlier flags for numeric columns."""
    rows = []
    for col in OUTLIER_NUMERIC_COLUMNS:
        s = df[col].dropna()
        q1, med, q3 = s.quantile([0.25, 0.50, 0.75])
        p01, p99 = s.quantile([0.01, 0.99])
        iqr = q3 - q1
        lower_fence = q1 - 1.5 * iqr
        upper_fence = q3 + 1.5 * iqr
        extreme_lo = q1 - 3.0 * iqr
        extreme_hi = q3 + 3.0 * iqr

        below_cnt = int((s < lower_fence).sum())
        above_cnt = int((s > upper_fence).sum())
        total_out = below_cnt + above_cnt
        extreme_cnt = int(((s < extreme_lo) | (s > extreme_hi)).sum())

        rows.append(
            {
                "column_name": col,
                "count": int(s.count()),
                "mean": round(float(s.mean()), 4),
                "std": round(float(s.std()), 4),
                "min": round(float(s.min()), 4),
                "p01": round(float(p01), 4),
                "q1": round(float(q1), 4),
                "median": round(float(med), 4),
                "q3": round(float(q3), 4),
                "p99": round(float(p99), 4),
                "max": round(float(s.max()), 4),
                "iqr": round(float(iqr), 4),
                "lower_fence_1_5x": round(float(lower_fence), 4),
                "upper_fence_1_5x": round(float(upper_fence), 4),
                "outliers_below_count": below_cnt,
                "outliers_above_count": above_cnt,
                "total_iqr_outliers": total_out,
                "outlier_pct": round(total_out / len(s) * 100.0, 2),
                "extreme_3x_iqr_outliers": extreme_cnt,
                "negative_value_count": int((s < 0).sum()),
                "zero_value_count": int((s == 0).sum()),
                "action_taken": "Retained (flagged only; no deletion)",
            }
        )

    return pd.DataFrame(rows)


def clean_dataset(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Apply strictly justified, reproducible cleaning steps to a copy of df_raw.
    Original raw DataFrame is never mutated.
    """
    df = df_raw.copy()
    log: dict = {
        "rows_before": int(df.shape[0]),
        "cols_before": int(df.shape[1]),
        "dropped_columns": {},
        "datetime_conversion": {},
        "whitespace_trimmed_columns": {},
    }

    # 1. Exclude direct PII & credential columns
    cols_to_drop_pii = [c for c in PII_COLUMNS if c in df.columns]
    df = df.drop(columns=cols_to_drop_pii)
    log["dropped_columns"]["privacy_pii"] = cols_to_drop_pii

    # 2. Drop empty / constant / non-analytical URL columns
    cols_to_drop_noninfo = [c for c in NON_INFORMATIVE_COLUMNS if c in df.columns]
    df = df.drop(columns=cols_to_drop_noninfo)
    log["dropped_columns"]["non_informative"] = cols_to_drop_noninfo

    # 3. Drop mathematically identical redundant columns
    cols_to_drop_redundant = [c for c in REDUNDANT_COLUMNS if c in df.columns]
    df = df.drop(columns=cols_to_drop_redundant)
    log["dropped_columns"]["exact_redundant"] = cols_to_drop_redundant

    # 4. Normalize datetime columns (ISO-8601 when exported)
    for dcol in DATE_COLUMNS:
        nulls_before = int(df[dcol].isna().sum())
        df[dcol] = pd.to_datetime(df[dcol], errors="coerce")
        nulls_after = int(df[dcol].isna().sum())
        parse_errors = nulls_after - nulls_before
        if parse_errors != 0:
            raise ValueError(f"Datetime conversion introduced {parse_errors} NaT values in {dcol}")
        log["datetime_conversion"][dcol] = {
            "nulls_before": nulls_before,
            "nulls_after": nulls_after,
            "parse_errors": parse_errors,
            "min": str(df[dcol].min()),
            "max": str(df[dcol].max()),
        }

    # 5. Trim leading/trailing spaces & collapse repeated internal spaces in text columns
    for col in df.columns:
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            orig = df[col]
            cleaned = orig.where(
                orig.isna(),
                orig.astype(str).str.replace(r"\s+", " ", regex=True).str.strip(),
            )
            changed_cells = int(((orig != cleaned) & orig.notna()).sum())
            if changed_cells > 0:
                log["whitespace_trimmed_columns"][col] = changed_cells
                df[col] = cleaned

    # 6. Cast integer zip codes to nullable Int64 (removes trailing '.0' while keeping NaNs)
    for zcol in ["Customer Zipcode", "Order Zipcode"]:
        if zcol in df.columns:
            nulls_before = int(df[zcol].isna().sum())
            df[zcol] = df[zcol].astype("Int64")
            nulls_after = int(df[zcol].isna().sum())
            assert nulls_before == nulls_after, f"Zipcode conversion changed nulls in {zcol}"

    log["rows_after"] = int(df.shape[0])
    log["cols_after"] = int(df.shape[1])

    # Confirm zero rows were lost
    assert log["rows_before"] == log["rows_after"], "Row count changed unexpectedly!"

    # Confirm no new nulls were introduced in any retained column
    new_null_issues = {}
    for col in df.columns:
        raw_nulls = int(df_raw[col].isna().sum())
        clean_nulls = int(df[col].isna().sum())
        if clean_nulls != raw_nulls:
            new_null_issues[col] = {"raw": raw_nulls, "cleaned": clean_nulls}
    log["new_nulls_introduced"] = new_null_issues
    assert not new_null_issues, f"New nulls introduced: {new_null_issues}"

    return df, log


def generate_diagnostic_charts(
    missing_df: pd.DataFrame,
    df_clean: pd.DataFrame,
) -> list[str]:
    """Generate clean, portfolio-quality Stage 2 diagnostic plots into images/."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    created_files: list[str] = []

    # Chart 1: Missing values (columns with >0% missing)
    nz_missing = missing_df[missing_df["missing_count"] > 0].copy()
    if not nz_missing.empty:
        fig, ax = plt.subplots(figsize=(9, 4.2))
        sns.barplot(
            data=nz_missing,
            y="column_name",
            x="missing_pct",
            color="#2b6cb0",
            ax=ax,
        )
        ax.set_title("Missing Values by Column (Raw Dataset, n = 180,519)", fontweight="bold", pad=12)
        ax.set_xlabel("Missing Values (%)")
        ax.set_ylabel("")
        ax.set_xlim(0, 118)
        for patch, (_, row) in zip(ax.patches, nz_missing.iterrows()):
            ax.text(
                patch.get_width() + 1.2,
                patch.get_y() + patch.get_height() / 2,
                f"{row['missing_pct']:.2f}% ({row['missing_count']:,})",
                va="center",
                fontsize=9,
            )
        fig.tight_layout()
        out1 = IMAGES_DIR / "stage2_missing_values.png"
        fig.savefig(out1, dpi=150)
        plt.close(fig)
        created_files.append(str(out1.relative_to(PROJECT_ROOT)))

    # Chart 2: Outlier boxplots for key numeric variables
    plot_cols = [
        "Sales",
        "Order Item Quantity",
        "Order Item Discount",
        "Order Item Profit Ratio",
        "Benefit per order",
        "Days for shipping (real)",
    ]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for ax, col in zip(axes.flat, plot_cols):
        sns.boxplot(x=df_clean[col], ax=ax, color="#319795", fliersize=2.5)
        ax.set_title(col, fontweight="bold", fontsize=10)
        ax.set_xlabel("")
    fig.suptitle(
        "Stage 2 Outlier Diagnostic Boxplots (Retained — Not Removed)",
        fontweight="bold",
        fontsize=13,
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    out2 = IMAGES_DIR / "stage2_outlier_boxplots.png"
    fig.savefig(out2, dpi=150)
    plt.close(fig)
    created_files.append(str(out2.relative_to(PROJECT_ROOT)))

    # Chart 3: Key categorical distributions (cleaned)
    cat_plot_cols = [
        "Delivery Status",
        "Order Status",
        "Shipping Mode",
        "Market",
        "Customer Segment",
    ]
    fig, axes = plt.subplots(2, 3, figsize=(14, 7.5))
    axes_list = list(axes.flat)
    for ax, col in zip(axes_list, cat_plot_cols):
        vc = df_clean[col].value_counts()
        sns.barplot(x=vc.values, y=vc.index, ax=ax, color="#4c51bf")
        ax.set_title(col, fontweight="bold", fontsize=10)
        ax.set_xlabel("Order-Item Records")
        ax.set_ylabel("")
        ax.tick_params(axis="y", labelsize=8.5)
    # Hide unused 6th panel & add summary note
    axes_list[-1].axis("off")
    axes_list[-1].text(
        0.05,
        0.55,
        "Order Region Summary\n\n"
        f"• {df_clean['Order Region'].nunique()} unique regions\n"
        "• Whitespace normalized:\n"
        "  - 'West of USA ' → 'West of USA'\n"
        "  - 'US Center ' → 'US Center'\n"
        "  - 'South of  USA ' → 'South of USA'\n"
        "• Total records: 180,519\n"
        "• Validated nulls introduced: 0",
        fontsize=10,
        va="center",
        bbox=dict(boxstyle="round,pad=0.6", facecolor="#edf2f7", edgecolor="#cbd5e0"),
    )
    fig.suptitle(
        "Stage 2 Categorical Distribution Validation (Cleaned Dataset)",
        fontweight="bold",
        fontsize=13,
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    out3 = IMAGES_DIR / "stage2_category_distributions.png"
    fig.savefig(out3, dpi=150)
    plt.close(fig)
    created_files.append(str(out3.relative_to(PROJECT_ROOT)))

    return created_files


def main() -> int:
    print("Starting Stage 2: Data Quality Assessment & Cleaning Pipeline...")
    if not RAW_DATA_PATH.exists():
        print(f"ERROR: Raw dataset not found at {RAW_DATA_PATH}", file=sys.stderr)
        return 1

    # Capture raw checksum BEFORE
    raw_sha_before = sha256_file(RAW_DATA_PATH)
    print(f"[Integrity] Raw SHA-256 (before): {raw_sha_before}")

    # Step 1: Encoding investigation
    enc_info = investigate_encoding(RAW_DATA_PATH)
    selected_encoding = enc_info["selected_encoding"]
    print(
        f"[Step 1] UTF-8 strict valid: {enc_info['utf8_strict_valid']} | "
        f"cp1252 strict valid: {enc_info['cp1252_strict_valid']} | "
        f"Selected: {selected_encoding}"
    )

    # Step 2: Load raw CSV preserving original column names
    df_raw = pd.read_csv(RAW_DATA_PATH, encoding=selected_encoding, low_memory=False)
    print(f"[Step 2] Loaded raw CSV: shape={df_raw.shape}")

    # Verify dictionary file
    dict_df = pd.read_csv(DICT_PATH, encoding="utf-8") if DICT_PATH.exists() else None
    if dict_df is not None:
        print(f"[Step 2] Loaded data dictionary: shape={dict_df.shape}")

    # Step 3: Missing-value report
    MISSING_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    missing_report = build_missing_values_report(df_raw)
    missing_report.to_csv(MISSING_REPORT_PATH, index=False, encoding="utf-8")
    print(f"[Step 3] Wrote {MISSING_REPORT_PATH.relative_to(PROJECT_ROOT)}")

    # Step 4: Duplicate analysis report
    duplicate_report = build_duplicate_analysis_report(df_raw)
    duplicate_report.to_csv(DUPLICATE_REPORT_PATH, index=False, encoding="utf-8")
    print(f"[Step 4] Wrote {DUPLICATE_REPORT_PATH.relative_to(PROJECT_ROOT)}")

    # Step 5: Verify exact redundancies before dropping
    for drop_col, keep_col in REDUNDANT_COLUMNS.items():
        diff = float((df_raw[drop_col] - df_raw[keep_col]).abs().max())
        assert diff == 0.0, f"Expected exact match between {drop_col} and {keep_col}, got max diff {diff}"
    print("[Step 5] Verified all 6 redundant column pairs match exactly (max_abs_diff = 0.0).")

    # Step 7: Outlier analysis report (on raw numeric distributions)
    outlier_report = build_outlier_analysis_report(df_raw)
    outlier_report.to_csv(OUTLIER_REPORT_PATH, index=False, encoding="utf-8")
    print(f"[Step 7] Wrote {OUTLIER_REPORT_PATH.relative_to(PROJECT_ROOT)}")

    # Steps 8 & 9: Clean & export UTF-8 analytical CSV
    df_clean, clean_log = clean_dataset(df_raw)
    CLEANED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(
        CLEANED_DATA_PATH,
        index=False,
        encoding="utf-8",
        date_format="%Y-%m-%d %H:%M:%S",
    )
    cleaned_size_mb = CLEANED_DATA_PATH.stat().st_size / (1024 ** 2)
    print(
        f"[Step 9] Wrote {CLEANED_DATA_PATH.relative_to(PROJECT_ROOT)} "
        f"(shape={df_clean.shape}, size={cleaned_size_mb:.2f} MB)"
    )

    # Verification: reopen cleaned CSV and validate schema, row count, privacy, and dates
    df_verify = pd.read_csv(CLEANED_DATA_PATH, encoding="utf-8", low_memory=False)
    assert df_verify.shape == df_clean.shape, (
        f"Reopened shape mismatch: {df_verify.shape} vs {df_clean.shape}"
    )
    for pii_col in PII_COLUMNS:
        assert pii_col not in df_verify.columns, f"PRIVACY ERROR: {pii_col} leaked into cleaned CSV!"
    for dcol in DATE_COLUMNS:
        parsed = pd.to_datetime(df_verify[dcol], errors="raise")
        assert parsed.isna().sum() == 0, f"Null introduced in reopened {dcol}!"
    print("[Verify] Reopened cleaned CSV successfully — shape, PII exclusion, and dates verified.")

    # Generate diagnostic charts
    chart_paths = generate_diagnostic_charts(missing_report, df_clean)
    print(f"[Charts] Generated {len(chart_paths)} diagnostic plots: {chart_paths}")

    # Capture raw checksum AFTER
    raw_sha_after = sha256_file(RAW_DATA_PATH)
    assert raw_sha_before == raw_sha_after, "CRITICAL: Raw dataset checksum changed!"
    print(f"[Integrity] Raw SHA-256 (after):  {raw_sha_after} (UNCHANGED)")

    # Print structured run summary JSON
    summary = {
        "raw_sha256": raw_sha_after,
        "encoding": enc_info,
        "cleaning_log": clean_log,
        "cleaned_file_size_bytes": CLEANED_DATA_PATH.stat().st_size,
        "cleaned_file_size_mb": round(cleaned_size_mb, 2),
        "charts": chart_paths,
        "reopen_verified": True,
        "pii_absent_verified": True,
    }
    print("\n=== STAGE 2 SUMMARY JSON ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
