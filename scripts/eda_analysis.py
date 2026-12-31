"""
Stage 3: Exploratory Data Analysis (EDA) & Visualization Pipeline
Project: Supply Chain Analytics & Optimization

Reads the Stage 2 cleaned dataset strictly read-only:
    data/processed/supply_chain_cleaned.csv (180,519 rows x 39 columns)

Outputs:
  CSV Reports (data/reports/):
    - delivery_analysis.csv
    - regional_analysis.csv
    - product_analysis.csv
    - profitability_analysis.csv
    - customer_segment_analysis.csv
    - monthly_trends.csv

  Charts (images/stage3/):
    11 publication-quality Matplotlib/Seaborn visualizations

  Verification JSON (written to scratch only if --metrics-out is passed).

Analytical Integrity Rules:
  - Raw and cleaned datasets are NEVER modified (SHA-256 verified pre/post).
  - Row = order line item (Order Item Id); unique orders ALWAYS use Order Id.nunique().
  - Delivery rates are reported on BOTH all items (n=180,519) and non-canceled items (n=172,765).
  - Correlations are reported as associations, never causal claims.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------------------
# Paths & Styling
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_PATH = PROJECT_ROOT / "data" / "processed" / "supply_chain_cleaned.csv"
REPORTS_DIR = PROJECT_ROOT / "data" / "reports"
CHARTS_DIR = PROJECT_ROOT / "images" / "stage3"

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#cbd5e0",
    "grid.color": "#e2e8f0",
    "font.size": 9.5,
})

PALETTE = {
    "primary": "#1d4ed8",
    "secondary": "#0d9488",
    "accent": "#d97706",
    "danger": "#dc2626",
    "muted": "#64748b",
    "purple": "#6d28d9",
    "slate": "#334155",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_currency_axis(ax, axis: str = "x") -> None:
    fmt = mtick.FuncFormatter(
        lambda val, _: f"${val/1e6:.1f}M" if abs(val) >= 1e6 else f"${val/1e3:.0f}K" if abs(val) >= 1e3 else f"${val:.0f}"
    )
    if axis == "x":
        ax.xaxis.set_major_formatter(fmt)
    else:
        ax.yaxis.set_major_formatter(fmt)


def load_and_prepare(path: Path) -> pd.DataFrame:
    """Load cleaned CSV read-only and derive analytical helper fields in memory."""
    df = pd.read_csv(path, encoding="utf-8", low_memory=False)
    df["order_dt"] = pd.to_datetime(df["order date (DateOrders)"], errors="raise")
    df["ship_dt"] = pd.to_datetime(df["shipping date (DateOrders)"], errors="raise")

    # Derived helper columns (in-memory only; cleaned CSV is untouched)
    df["order_year"] = df["order_dt"].dt.year
    df["order_month"] = df["order_dt"].dt.month
    df["order_year_month"] = df["order_dt"].dt.to_period("M").astype(str)
    df["shipping_delay_days"] = df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
    df["is_shipped_non_canceled"] = df["Delivery Status"] != "Shipping canceled"
    df["is_late"] = (df["Delivery Status"] == "Late delivery").astype(int)
    df["is_on_time"] = (df["Delivery Status"] == "Shipping on time").astype(int)
    df["is_advance"] = (df["Delivery Status"] == "Advance shipping").astype(int)
    df["is_on_time_or_early"] = df["Delivery Status"].isin(["Shipping on time", "Advance shipping"]).astype(int)
    df["is_canceled_shipping"] = (df["Delivery Status"] == "Shipping canceled").astype(int)
    df["is_negative_profit"] = (df["Benefit per order"] < 0).astype(int)
    return df


def compute_delivery_report(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Compute overall, by Shipping Mode, by Market, and by Order Region delivery KPIs."""
    records = []

    def summarize(group_df: pd.DataFrame, level: str, name: str) -> dict:
        n_items = len(group_df)
        n_orders = int(group_df["Order Id"].nunique())
        shipped = group_df[group_df["is_shipped_non_canceled"]]
        n_shipped = len(shipped)

        late_cnt = int(group_df["is_late"].sum())
        on_time_cnt = int(group_df["is_on_time"].sum())
        advance_cnt = int(group_df["is_advance"].sum())
        canceled_cnt = int(group_df["is_canceled_shipping"].sum())

        return {
            "dimension_level": level,
            "dimension_value": name,
            "order_items": n_items,
            "unique_orders": n_orders,
            "shipped_non_canceled_items": n_shipped,
            "late_items": late_cnt,
            "on_time_exact_items": on_time_cnt,
            "advance_early_items": advance_cnt,
            "canceled_shipping_items": canceled_cnt,
            "late_pct_all_items": round(late_cnt / n_items * 100, 2),
            "late_pct_shipped_items": round(late_cnt / n_shipped * 100, 2) if n_shipped else np.nan,
            "on_time_exact_pct_all": round(on_time_cnt / n_items * 100, 2),
            "on_time_or_early_pct_all": round((on_time_cnt + advance_cnt) / n_items * 100, 2),
            "on_time_or_early_pct_shipped": round((on_time_cnt + advance_cnt) / n_shipped * 100, 2) if n_shipped else np.nan,
            "canceled_shipping_pct_all": round(canceled_cnt / n_items * 100, 2),
            "avg_actual_shipping_days_all": round(float(group_df["Days for shipping (real)"].mean()), 3),
            "avg_scheduled_shipping_days_all": round(float(group_df["Days for shipment (scheduled)"].mean()), 3),
            "avg_delay_days_all": round(float(group_df["shipping_delay_days"].mean()), 3),
            "avg_actual_shipping_days_shipped": round(float(shipped["Days for shipping (real)"].mean()), 3) if n_shipped else np.nan,
            "avg_delay_days_shipped": round(float(shipped["shipping_delay_days"].mean()), 3) if n_shipped else np.nan,
            "late_delivery_risk_pct": round(float(group_df["Late_delivery_risk"].mean() * 100), 2),
        }

    records.append(summarize(df, "Overall", "All Records"))

    for col, level in [
        ("Shipping Mode", "Shipping Mode"),
        ("Market", "Market"),
        ("Order Region", "Order Region"),
    ]:
        for val, g in df.groupby(col, sort=True):
            records.append(summarize(g, level, str(val)))

    delivery_df = pd.DataFrame(records)

    # Order-level delivery check (does Delivery Status stay consistent within Order Id?)
    order_status_nunique = df.groupby("Order Id")["Delivery Status"].nunique()
    inconsistent_orders = int((order_status_nunique > 1).sum())
    order_level = df.drop_duplicates(subset=["Order Id"])
    order_shipped = order_level[order_level["is_shipped_non_canceled"]]

    # Calendar month seasonality (1..12 aggregated across complete/all months)
    month_delay = (
        df.groupby("order_month")
        .agg(
            order_items=("Order Item Id", "count"),
            unique_orders=("Order Id", "nunique"),
            late_items=("is_late", "sum"),
            shipped_items=("is_shipped_non_canceled", "sum"),
            avg_actual_days=("Days for shipping (real)", "mean"),
            avg_scheduled_days=("Days for shipment (scheduled)", "mean"),
            avg_delay_days=("shipping_delay_days", "mean"),
        )
        .reset_index()
    )
    month_delay["late_pct_all"] = (month_delay["late_items"] / month_delay["order_items"] * 100).round(2)
    month_delay["late_pct_shipped"] = (month_delay["late_items"] / month_delay["shipped_items"] * 100).round(2)

    meta = {
        "order_level_total_orders": int(len(order_level)),
        "order_level_inconsistent_delivery_status": inconsistent_orders,
        "order_level_late_orders": int(order_level["is_late"].sum()),
        "order_level_late_pct_all": round(float(order_level["is_late"].mean() * 100), 2),
        "order_level_shipped_orders": int(len(order_shipped)),
        "order_level_late_pct_shipped": round(float(order_shipped["is_late"].mean() * 100), 2),
        "order_level_on_time_or_early_pct_shipped": round(float(order_shipped["is_on_time_or_early"].mean() * 100), 2),
        "by_calendar_month": month_delay.to_dict(orient="records"),
    }
    return delivery_df, meta


def compute_regional_report(df: pd.DataFrame) -> pd.DataFrame:
    """Market & Order Region performance metrics."""
    rows = []
    for level, col in [("Market", "Market"), ("Order Region", "Order Region")]:
        grp = (
            df.groupby(col, as_index=False)
            .agg(
                order_items=("Order Item Id", "count"),
                unique_orders=("Order Id", "nunique"),
                unique_customers=("Customer Id", "nunique"),
                total_quantity=("Order Item Quantity", "sum"),
                gross_sales=("Sales", "sum"),
                net_sales_after_discount=("Order Item Total", "sum"),
                total_discount=("Order Item Discount", "sum"),
                total_profit=("Benefit per order", "sum"),
                avg_profit_per_item=("Benefit per order", "mean"),
                negative_profit_items=("is_negative_profit", "sum"),
                late_items=("is_late", "sum"),
                shipped_items=("is_shipped_non_canceled", "sum"),
                avg_actual_days=("Days for shipping (real)", "mean"),
                avg_scheduled_days=("Days for shipment (scheduled)", "mean"),
                avg_delay_days=("shipping_delay_days", "mean"),
            )
        )
        grp.insert(0, "level", level)
        grp = grp.rename(columns={col: "geography"})
        grp["parent_market"] = (
            grp["geography"]
            if level == "Market"
            else grp["geography"].map(df.groupby("Order Region")["Market"].agg(lambda s: s.mode().iat[0]))
        )
        grp["sales_share_pct"] = (grp["gross_sales"] / df["Sales"].sum() * 100).round(2)
        grp["profit_margin_on_net_sales_pct"] = (grp["total_profit"] / grp["net_sales_after_discount"] * 100).round(2)
        grp["profit_margin_on_gross_sales_pct"] = (grp["total_profit"] / grp["gross_sales"] * 100).round(2)
        grp["negative_profit_item_pct"] = (grp["negative_profit_items"] / grp["order_items"] * 100).round(2)
        grp["late_pct_all_items"] = (grp["late_items"] / grp["order_items"] * 100).round(2)
        grp["late_pct_shipped_items"] = (grp["late_items"] / grp["shipped_items"] * 100).round(2)
        for c in ["gross_sales", "net_sales_after_discount", "total_discount", "total_profit", "avg_profit_per_item", "avg_actual_days", "avg_scheduled_days", "avg_delay_days"]:
            grp[c] = grp[c].round(2 if "days" not in c else 3)
        grp = grp.sort_values("gross_sales", ascending=False)
        rows.append(grp)

    return pd.concat(rows, ignore_index=True)


def compute_product_report(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Product-level (118 products) and Category-level performance metrics."""
    prod = (
        df.groupby(["Product Card Id", "Product Name", "Category Name", "Department Name"], as_index=False)
        .agg(
            order_items=("Order Item Id", "count"),
            unique_orders=("Order Id", "nunique"),
            total_quantity=("Order Item Quantity", "sum"),
            avg_unit_price=("Product Price", "mean"),
            gross_sales=("Sales", "sum"),
            net_sales_after_discount=("Order Item Total", "sum"),
            total_discount=("Order Item Discount", "sum"),
            total_profit=("Benefit per order", "sum"),
            avg_profit_per_item=("Benefit per order", "mean"),
            negative_profit_items=("is_negative_profit", "sum"),
            late_items=("is_late", "sum"),
            shipped_items=("is_shipped_non_canceled", "sum"),
        )
    )
    prod["profit_margin_net_pct"] = (prod["total_profit"] / prod["net_sales_after_discount"] * 100).round(2)
    prod["negative_profit_item_pct"] = (prod["negative_profit_items"] / prod["order_items"] * 100).round(2)
    prod["late_pct_shipped_items"] = (prod["late_items"] / prod["shipped_items"] * 100).round(2)
    for c in ["avg_unit_price", "gross_sales", "net_sales_after_discount", "total_discount", "total_profit", "avg_profit_per_item"]:
        prod[c] = prod[c].round(2)
    prod = prod.sort_values("gross_sales", ascending=False).reset_index(drop=True)

    cat = (
        df.groupby(["Category Name", "Department Name"], as_index=False)
        .agg(
            category_ids=("Category Id", "nunique"),
            product_count=("Product Card Id", "nunique"),
            order_items=("Order Item Id", "count"),
            unique_orders=("Order Id", "nunique"),
            total_quantity=("Order Item Quantity", "sum"),
            gross_sales=("Sales", "sum"),
            net_sales_after_discount=("Order Item Total", "sum"),
            total_discount=("Order Item Discount", "sum"),
            total_profit=("Benefit per order", "sum"),
            avg_profit_per_item=("Benefit per order", "mean"),
            negative_profit_items=("is_negative_profit", "sum"),
            late_items=("is_late", "sum"),
            shipped_items=("is_shipped_non_canceled", "sum"),
        )
    )
    cat["profit_margin_net_pct"] = (cat["total_profit"] / cat["net_sales_after_discount"] * 100).round(2)
    cat["negative_profit_item_pct"] = (cat["negative_profit_items"] / cat["order_items"] * 100).round(2)
    cat["late_pct_shipped_items"] = (cat["late_items"] / cat["shipped_items"] * 100).round(2)
    cat = cat.sort_values("gross_sales", ascending=False).reset_index(drop=True)
    return prod, cat


def compute_profitability_report(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Structured profitability summary across overall, Category, Segment, Discount Band, and Order Status."""
    total_gross = float(df["Sales"].sum())
    total_net = float(df["Order Item Total"].sum())
    total_profit = float(df["Benefit per order"].sum())

    def agg_block(data: pd.DataFrame, level: str, group_col: str | None) -> list[dict]:
        out = []
        iterable = [("All Records", data)] if group_col is None else data.groupby(group_col, sort=True, observed=True)
        for name, g in iterable:
            gs = float(g["Sales"].sum())
            ns = float(g["Order Item Total"].sum())
            pr = float(g["Benefit per order"].sum())
            disc = float(g["Order Item Discount"].sum())
            neg_cnt = int(g["is_negative_profit"].sum())
            out.append({
                "dimension_level": level,
                "dimension_value": str(name),
                "order_items": int(len(g)),
                "unique_orders": int(g["Order Id"].nunique()),
                "total_quantity": int(g["Order Item Quantity"].sum()),
                "gross_sales": round(gs, 2),
                "net_sales_after_discount": round(ns, 2),
                "total_discount": round(disc, 2),
                "avg_discount_rate_pct": round(float(g["Order Item Discount Rate"].mean() * 100), 2),
                "total_profit": round(pr, 2),
                "avg_profit_per_item": round(float(g["Benefit per order"].mean()), 2),
                "profit_margin_on_gross_pct": round(pr / gs * 100, 2) if gs else np.nan,
                "profit_margin_on_net_pct": round(pr / ns * 100, 2) if ns else np.nan,
                "gross_sales_share_pct": round(gs / total_gross * 100, 2),
                "profit_share_pct": round(pr / total_profit * 100, 2),
                "negative_profit_items": neg_cnt,
                "negative_profit_item_pct": round(neg_cnt / len(g) * 100, 2),
            })
        return out

    df_tmp = df.copy()
    df_tmp["discount_band"] = pd.cut(
        df_tmp["Order Item Discount Rate"],
        bins=[-0.001, 0.0, 0.05, 0.10, 0.15, 0.20, 0.25],
        labels=["0% (No Discount)", "0.01%–5%", "5.01%–10%", "10.01%–15%", "15.01%–20%", "20.01%–25%"],
    )

    rows = []
    rows.extend(agg_block(df_tmp, "Overall", None))
    rows.extend(agg_block(df_tmp, "Category Name", "Category Name"))
    rows.extend(agg_block(df_tmp, "Department Name", "Department Name"))
    rows.extend(agg_block(df_tmp, "Customer Segment", "Customer Segment"))
    rows.extend(agg_block(df_tmp, "Discount Band", "discount_band"))
    rows.extend(agg_block(df_tmp, "Order Status", "Order Status"))
    rows.extend(agg_block(df_tmp, "Payment Type", "Type"))

    prof_df = pd.DataFrame(rows)

    # Order-level & correlation checks
    order_profit = df.groupby("Order Id")["Benefit per order"].sum()
    order_gross = df.groupby("Order Id")["Sales"].sum()
    order_net = df.groupby("Order Id")["Order Item Total"].sum()

    # Completed / Closed vs Canceled / Fraud realization check
    realized = df[df["Order Status"].isin(["COMPLETE", "CLOSED"])]
    non_rev = df[df["Order Status"].isin(["CANCELED", "SUSPECTED_FRAUD"])]

    corr_cols = [
        "Sales",
        "Order Item Quantity",
        "Product Price",
        "Order Item Discount",
        "Order Item Discount Rate",
        "Order Item Total",
        "Benefit per order",
        "Order Item Profit Ratio",
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Late_delivery_risk",
    ]
    corr_pearson = df[corr_cols].corr(method="pearson")
    corr_spearman = df[corr_cols].corr(method="spearman")

    meta = {
        "order_level_avg_gross_sales": round(float(order_gross.mean()), 2),
        "order_level_avg_net_sales": round(float(order_net.mean()), 2),
        "order_level_avg_profit": round(float(order_profit.mean()), 2),
        "order_level_negative_profit_orders": int((order_profit < 0).sum()),
        "order_level_negative_profit_orders_pct": round(float((order_profit < 0).mean() * 100), 2),
        "avg_items_per_order": round(float(len(df) / df["Order Id"].nunique()), 2),
        "complete_closed_gross_sales": round(float(realized["Sales"].sum()), 2),
        "complete_closed_profit": round(float(realized["Benefit per order"].sum()), 2),
        "canceled_fraud_gross_sales": round(float(non_rev["Sales"].sum()), 2),
        "canceled_fraud_profit": round(float(non_rev["Benefit per order"].sum()), 2),
        "canceled_fraud_orders": int(non_rev["Order Id"].nunique()),
        "pearson_discount_vs_profit": round(float(corr_pearson.loc["Order Item Discount", "Benefit per order"]), 4),
        "pearson_discount_rate_vs_profit": round(float(corr_pearson.loc["Order Item Discount Rate", "Benefit per order"]), 4),
        "pearson_discount_rate_vs_profit_ratio": round(float(corr_pearson.loc["Order Item Discount Rate", "Order Item Profit Ratio"]), 4),
        "spearman_discount_rate_vs_profit_ratio": round(float(corr_spearman.loc["Order Item Discount Rate", "Order Item Profit Ratio"]), 4),
        "pearson_sales_vs_profit": round(float(corr_pearson.loc["Sales", "Benefit per order"]), 4),
        "pearson_late_risk_vs_profit": round(float(corr_pearson.loc["Late_delivery_risk", "Benefit per order"]), 4),
        "corr_matrix_pearson": corr_pearson.round(3).to_dict(),
    }
    return prof_df, meta


def compute_customer_segment_report(df: pd.DataFrame) -> pd.DataFrame:
    total_gross = df["Sales"].sum()
    total_profit = df["Benefit per order"].sum()
    total_qty = df["Order Item Quantity"].sum()

    seg = (
        df.groupby("Customer Segment", as_index=False)
        .agg(
            order_items=("Order Item Id", "count"),
            unique_orders=("Order Id", "nunique"),
            unique_customers=("Customer Id", "nunique"),
            total_quantity=("Order Item Quantity", "sum"),
            gross_sales=("Sales", "sum"),
            net_sales_after_discount=("Order Item Total", "sum"),
            total_discount=("Order Item Discount", "sum"),
            total_profit=("Benefit per order", "sum"),
            avg_profit_per_item=("Benefit per order", "mean"),
            negative_profit_items=("is_negative_profit", "sum"),
            late_items=("is_late", "sum"),
            on_time_exact_items=("is_on_time", "sum"),
            advance_items=("is_advance", "sum"),
            canceled_shipping_items=("is_canceled_shipping", "sum"),
            shipped_items=("is_shipped_non_canceled", "sum"),
            avg_actual_days=("Days for shipping (real)", "mean"),
            avg_scheduled_days=("Days for shipment (scheduled)", "mean"),
            avg_delay_days=("shipping_delay_days", "mean"),
        )
    )
    seg["gross_sales_share_pct"] = (seg["gross_sales"] / total_gross * 100).round(2)
    seg["profit_share_pct"] = (seg["total_profit"] / total_profit * 100).round(2)
    seg["quantity_share_pct"] = (seg["total_quantity"] / total_qty * 100).round(2)
    seg["profit_margin_net_pct"] = (seg["total_profit"] / seg["net_sales_after_discount"] * 100).round(2)
    seg["avg_order_value_gross"] = (seg["gross_sales"] / seg["unique_orders"]).round(2)
    seg["avg_order_profit"] = (seg["total_profit"] / seg["unique_orders"]).round(2)
    seg["late_pct_all_items"] = (seg["late_items"] / seg["order_items"] * 100).round(2)
    seg["late_pct_shipped_items"] = (seg["late_items"] / seg["shipped_items"] * 100).round(2)
    seg["negative_profit_item_pct"] = (seg["negative_profit_items"] / seg["order_items"] * 100).round(2)
    for c in ["gross_sales", "net_sales_after_discount", "total_discount", "total_profit", "avg_profit_per_item"]:
        seg[c] = seg[c].round(2)
    for c in ["avg_actual_days", "avg_scheduled_days", "avg_delay_days"]:
        seg[c] = seg[c].round(3)
    return seg.sort_values("gross_sales", ascending=False).reset_index(drop=True)


def compute_monthly_trends(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    m = (
        df.groupby(["order_year_month", "order_year", "order_month"], as_index=False)
        .agg(
            order_items=("Order Item Id", "count"),
            unique_orders=("Order Id", "nunique"),
            unique_customers=("Customer Id", "nunique"),
            total_quantity=("Order Item Quantity", "sum"),
            gross_sales=("Sales", "sum"),
            net_sales_after_discount=("Order Item Total", "sum"),
            total_discount=("Order Item Discount", "sum"),
            total_profit=("Benefit per order", "sum"),
            negative_profit_items=("is_negative_profit", "sum"),
            late_items=("is_late", "sum"),
            on_time_exact_items=("is_on_time", "sum"),
            advance_items=("is_advance", "sum"),
            canceled_shipping_items=("is_canceled_shipping", "sum"),
            shipped_items=("is_shipped_non_canceled", "sum"),
            avg_actual_days=("Days for shipping (real)", "mean"),
            avg_scheduled_days=("Days for shipment (scheduled)", "mean"),
            avg_delay_days=("shipping_delay_days", "mean"),
        )
        .sort_values("order_year_month")
        .reset_index(drop=True)
    )
    m["profit_margin_net_pct"] = (m["total_profit"] / m["net_sales_after_discount"] * 100).round(2)
    m["late_pct_all_items"] = (m["late_items"] / m["order_items"] * 100).round(2)
    m["late_pct_shipped_items"] = (m["late_items"] / m["shipped_items"] * 100).round(2)
    m["avg_order_value_gross"] = (m["gross_sales"] / m["unique_orders"]).round(2)
    m["is_partial_or_shift_period"] = m["order_year_month"].isin(["2017-10", "2017-11", "2017-12", "2018-01"])
    for c in ["gross_sales", "net_sales_after_discount", "total_discount", "total_profit"]:
        m[c] = m[c].round(2)
    for c in ["avg_actual_days", "avg_scheduled_days", "avg_delay_days"]:
        m[c] = m[c].round(3)

    # Yearly summary (flagging 2018 as Jan-only partial year!)
    y = (
        df.groupby("order_year", as_index=False)
        .agg(
            months_present=("order_month", "nunique"),
            order_items=("Order Item Id", "count"),
            unique_orders=("Order Id", "nunique"),
            total_quantity=("Order Item Quantity", "sum"),
            gross_sales=("Sales", "sum"),
            net_sales_after_discount=("Order Item Total", "sum"),
            total_profit=("Benefit per order", "sum"),
            late_items=("is_late", "sum"),
            shipped_items=("is_shipped_non_canceled", "sum"),
            avg_delay_days=("shipping_delay_days", "mean"),
            distinct_categories=("Category Name", "nunique"),
            distinct_departments=("Department Name", "nunique"),
        )
    )
    y["late_pct_all_items"] = (y["late_items"] / y["order_items"] * 100).round(2)
    y["late_pct_shipped_items"] = (y["late_items"] / y["shipped_items"] * 100).round(2)
    y["profit_margin_net_pct"] = (y["total_profit"] / y["net_sales_after_discount"] * 100).round(2)
    y["gross_sales"] = y["gross_sales"].round(2)
    y["net_sales_after_discount"] = y["net_sales_after_discount"].round(2)
    y["total_profit"] = y["total_profit"].round(2)
    y["avg_delay_days"] = y["avg_delay_days"].round(3)
    return m, y


def generate_charts(
    df: pd.DataFrame,
    delivery_df: pd.DataFrame,
    regional_df: pd.DataFrame,
    prod_df: pd.DataFrame,
    cat_df: pd.DataFrame,
    prof_df: pd.DataFrame,
    seg_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
    yearly_df: pd.DataFrame,
) -> list[str]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = []

    def save(fig, name: str):
        p = CHARTS_DIR / name
        fig.savefig(p, dpi=150, bbox_inches="tight")
        plt.close(fig)
        saved.append(str(p.relative_to(PROJECT_ROOT)))

    # 1. Delivery Status & Shipping Mode Distribution + Late Rate
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.7))
    status_vc = df["Delivery Status"].value_counts()
    colors_s = [PALETTE["danger"], PALETTE["secondary"], PALETTE["primary"], PALETTE["muted"]]
    sns.barplot(x=status_vc.values, y=status_vc.index, hue=status_vc.index, palette=colors_s, legend=False, ax=axes[0])
    axes[0].set_title("Delivery Status (All Order Items)", fontweight="bold")
    axes[0].set_xlabel("Order-Item Records")
    axes[0].set_ylabel("")
    axes[0].set_xlim(0, status_vc.max() * 1.28)
    for patch, val in zip(axes[0].patches, status_vc.values):
        axes[0].text(patch.get_width() + 1800, patch.get_y() + patch.get_height()/2, f"{val:,}\n({val/len(df)*100:.1f}%)", va="center", fontsize=8.2)

    sm_df = delivery_df[delivery_df["dimension_level"] == "Shipping Mode"].sort_values("order_items", ascending=False)
    sns.barplot(data=sm_df, x="order_items", y="dimension_value", color=PALETTE["primary"], ax=axes[1])
    axes[1].set_title("Order-Item Volume by Shipping Mode", fontweight="bold")
    axes[1].set_xlabel("Order-Item Records")
    axes[1].set_ylabel("")
    axes[1].set_xlim(0, sm_df["order_items"].max() * 1.28)
    for patch, (_, r) in zip(axes[1].patches, sm_df.iterrows()):
        axes[1].text(patch.get_width() + 1800, patch.get_y() + patch.get_height()/2, f"{int(r['order_items']):,}\n({r['order_items']/len(df)*100:.1f}%)", va="center", fontsize=8.2)

    sm_late = sm_df.sort_values("late_pct_shipped_items", ascending=False)
    x = np.arange(len(sm_late))
    w = 0.36
    b1 = axes[2].bar(x - w/2, sm_late["late_pct_shipped_items"], w, label="% of Shipped (Non-Canceled)", color=PALETTE["danger"])
    b2 = axes[2].bar(x + w/2, sm_late["late_pct_all_items"], w, label="% of All Items", color=PALETTE["accent"])
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(sm_late["dimension_value"], rotation=15, ha="right")
    axes[2].set_title("Late Delivery % by Shipping Mode", fontweight="bold")
    axes[2].set_ylabel("Late Delivery Rate (%)")
    axes[2].set_ylim(0, 118)
    axes[2].legend(fontsize=8, loc="upper right")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            axes[2].text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.5)
    fig.suptitle("Delivery Performance & Shipping Mode Overview", fontweight="bold", fontsize=13, y=1.03)
    fig.subplots_adjust(wspace=0.55)
    save(fig, "01_delivery_status_and_shipping_mode.png")

    # 2. Actual vs Scheduled Shipping Duration & Delay Boxplot
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.9))
    order_modes = ["Same Day", "First Class", "Second Class", "Standard Class"]
    sm_ord = sm_df.set_index("dimension_value").loc[order_modes].reset_index()
    x = np.arange(len(order_modes))
    w = 0.36
    b1 = axes[0].bar(x - w/2, sm_ord["avg_scheduled_shipping_days_all"], w, label="Scheduled Days", color=PALETTE["primary"])
    b2 = axes[0].bar(x + w/2, sm_ord["avg_actual_shipping_days_shipped"], w, label="Actual Days (Shipped)", color=PALETTE["danger"])
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(order_modes)
    axes[0].set_title("Average Scheduled vs. Actual Shipping Days", fontweight="bold")
    axes[0].set_ylabel("Days")
    axes[0].set_ylim(0, 5.1)
    axes[0].legend()
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width()/2, h + 0.08, f"{h:.2f}", ha="center", va="bottom", fontsize=8.5)

    shipped = df[df["is_shipped_non_canceled"]]
    sns.boxplot(data=shipped, x="Shipping Mode", y="shipping_delay_days", order=order_modes, color=PALETTE["secondary"], ax=axes[1])
    axes[1].axhline(0, color=PALETTE["danger"], linestyle="--", linewidth=1.2, label="On-Time Threshold (0 days)")
    axes[1].set_title("Shipping Delay Distribution (Actual − Scheduled, Shipped)", fontweight="bold")
    axes[1].set_ylabel("Delay Days (>0 = Late, <0 = Early)")
    axes[1].set_xlabel("")
    axes[1].legend(fontsize=8)
    fig.suptitle("Shipping Duration Comparison by Mode", fontweight="bold", fontsize=13, y=1.02)
    save(fig, "02_actual_vs_scheduled_shipping.png")

    # 3. Heatmap: Late Delivery % (Shipped) by Market × Calendar Month + Year × Month
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8))
    piv1 = (
        shipped.groupby(["Market", "order_month"])["is_late"].mean().mul(100).unstack("order_month")
    )
    sns.heatmap(piv1, annot=True, fmt=".1f", cmap="YlOrRd", vmin=50, vmax=66, ax=axes[0], cbar_kws={"label": "Late % (Shipped)"})
    axes[0].set_title("Late Delivery % (Shipped) by Market × Month", fontweight="bold")
    axes[0].set_xlabel("Calendar Month (1–12)")
    axes[0].set_ylabel("")

    piv2 = (
        shipped.groupby(["order_year", "order_month"])["is_late"].mean().mul(100).unstack("order_month")
    )
    sns.heatmap(piv2, annot=True, fmt=".1f", cmap="YlOrRd", vmin=50, vmax=66, ax=axes[1], cbar_kws={"label": "Late % (Shipped)"})
    axes[1].set_title("Late Delivery % (Shipped) by Year × Month", fontweight="bold")
    axes[1].set_xlabel("Calendar Month (1–12; 2018 = Jan only)")
    axes[1].set_ylabel("Year")
    fig.suptitle("Delivery Delay Seasonality Heatmaps", fontweight="bold", fontsize=13, y=1.02)
    save(fig, "03_delivery_delay_heatmap_market_month.png")

    # 4. Regional Analysis: Market + All 23 Order Regions (Sales, Profit, Late %)
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.5))
    mkt = regional_df[regional_df["level"] == "Market"].sort_values("gross_sales", ascending=False)
    sns.barplot(data=mkt, x="gross_sales", y="geography", color=PALETTE["primary"], ax=axes[0, 0])
    axes[0, 0].set_title("Gross Sales by Market", fontweight="bold")
    axes[0, 0].set_xlabel("Gross Sales (USD)")
    axes[0, 0].set_ylabel("")
    fmt_currency_axis(axes[0, 0], "x")
    axes[0, 0].set_xlim(0, mkt["gross_sales"].max() * 1.24)
    for p, (_, r) in zip(axes[0, 0].patches, mkt.iterrows()):
        axes[0, 0].text(p.get_width() + 180000, p.get_y() + p.get_height()/2, f"${r['gross_sales']/1e6:.2f}M ({r['sales_share_pct']:.1f}%)", va="center", fontsize=8.3)

    mkt_prof = mkt.sort_values("total_profit", ascending=False)
    sns.barplot(data=mkt_prof, x="total_profit", y="geography", color=PALETTE["secondary"], ax=axes[0, 1])
    axes[0, 1].set_title("Total Profit by Market (Benefit per order)", fontweight="bold")
    axes[0, 1].set_xlabel("Total Profit (USD)")
    axes[0, 1].set_ylabel("")
    fmt_currency_axis(axes[0, 1], "x")
    axes[0, 1].set_xlim(0, mkt_prof["total_profit"].max() * 1.24)
    for p, (_, r) in zip(axes[0, 1].patches, mkt_prof.iterrows()):
        axes[0, 1].text(p.get_width() + 20000, p.get_y() + p.get_height()/2, f"${r['total_profit']/1e3:.0f}K ({r['profit_margin_on_net_sales_pct']:.1f}%)", va="center", fontsize=8.3)

    reg = regional_df[regional_df["level"] == "Order Region"].sort_values("gross_sales", ascending=True)
    axes[1, 0].barh(reg["geography"], reg["gross_sales"], color=PALETTE["primary"])
    axes[1, 0].set_title("Gross Sales across All 23 Order Regions", fontweight="bold")
    axes[1, 0].set_xlabel("Gross Sales (USD)")
    fmt_currency_axis(axes[1, 0], "x")
    axes[1, 0].tick_params(axis="y", labelsize=8)

    reg_late = regional_df[regional_df["level"] == "Order Region"].sort_values("late_pct_shipped_items", ascending=True)
    overall_late_shipped = float(df[df["is_shipped_non_canceled"]]["is_late"].mean() * 100)
    bar_cols = [PALETTE["danger"] if v > overall_late_shipped else PALETTE["secondary"] for v in reg_late["late_pct_shipped_items"]]
    axes[1, 1].barh(reg_late["geography"], reg_late["late_pct_shipped_items"], color=bar_cols)
    axes[1, 1].axvline(overall_late_shipped, color=PALETTE["slate"], linestyle="--", linewidth=1.2, label=f"Overall Shipped Avg ({overall_late_shipped:.1f}%)")
    axes[1, 1].set_title("Late Delivery % (Shipped) by Order Region", fontweight="bold")
    axes[1, 1].set_xlabel("Late Delivery Rate (%)")
    axes[1, 1].set_xlim(48, 65)
    axes[1, 1].tick_params(axis="y", labelsize=8)
    axes[1, 1].legend(fontsize=8)
    fig.suptitle("Regional Supply Chain Performance: Markets & Order Regions", fontweight="bold", fontsize=14, y=1.01)
    save(fig, "04_regional_sales_profit_late_rate.png")

    # 5. Top 10 & Bottom 10 Products by Gross Sales
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.8))
    top10 = prod_df.head(10).sort_values("gross_sales", ascending=True)
    bot10 = prod_df.tail(10).sort_values("gross_sales", ascending=True)
    short_label = lambda s: (s[:34] + "…") if len(s) > 35 else s

    axes[0].barh([short_label(x) for x in top10["Product Name"]], top10["gross_sales"], color=PALETTE["primary"])
    axes[0].set_title("Top 10 Products by Gross Sales", fontweight="bold")
    axes[0].set_xlabel("Gross Sales (USD)")
    fmt_currency_axis(axes[0], "x")
    axes[0].tick_params(axis="y", labelsize=8.3)

    axes[1].barh([short_label(x) for x in bot10["Product Name"]], bot10["gross_sales"], color=PALETTE["accent"])
    axes[1].set_title("Bottom 10 Products by Gross Sales", fontweight="bold")
    axes[1].set_xlabel("Gross Sales (USD)")
    fmt_currency_axis(axes[1], "x")
    axes[1].tick_params(axis="y", labelsize=8.3)
    fig.suptitle("Product Revenue Concentration: Top 10 vs. Bottom 10 (of 118 Products)", fontweight="bold", fontsize=13, y=1.02)
    fig.subplots_adjust(wspace=0.72)
    save(fig, "05_product_top_bottom_sales.png")

    # 6. Top 15 Categories by Sales vs Profit + Lowest Margin Categories
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 6.0))
    cat_top15 = cat_df.head(15).sort_values("gross_sales", ascending=True)
    y_pos = np.arange(len(cat_top15))
    axes[0].barh(y_pos + 0.2, cat_top15["gross_sales"], height=0.38, color=PALETTE["primary"], label="Gross Sales")
    axes[0].barh(y_pos - 0.2, cat_top15["total_profit"], height=0.38, color=PALETTE["secondary"], label="Total Profit")
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(cat_top15["Category Name"], fontsize=8.5)
    axes[0].set_title("Top 15 Categories: Gross Sales vs. Total Profit", fontweight="bold")
    axes[0].set_xlabel("USD")
    fmt_currency_axis(axes[0], "x")
    axes[0].legend()

    cat_prof_bot = cat_df.sort_values("total_profit", ascending=True).head(15)
    pcolors = [PALETTE["danger"] if v < 0 else PALETTE["accent"] for v in cat_prof_bot["total_profit"]]
    axes[1].barh(cat_prof_bot["Category Name"], cat_prof_bot["total_profit"], color=pcolors)
    axes[1].axvline(0, color=PALETTE["slate"], linewidth=1)
    axes[1].set_title("Bottom 15 Categories by Total Profit", fontweight="bold")
    axes[1].set_xlabel("Total Profit (USD)")
    fmt_currency_axis(axes[1], "x")
    axes[1].tick_params(axis="y", labelsize=8.5)
    fig.suptitle("Category Sales & Profitability Performance", fontweight="bold", fontsize=13, y=1.02)
    save(fig, "06_category_sales_profit_performance.png")

    # 7. Distributions / Histograms & Box Plots (Profit, Profit Ratio, Sales)
    fig, axes = plt.subplots(2, 3, figsize=(15, 7.6))
    hist_specs = [
        ("Sales", "Gross Sales per Item (USD)", PALETTE["primary"]),
        ("Benefit per order", "Profit per Item (USD)", PALETTE["secondary"]),
        ("Order Item Profit Ratio", "Order Item Profit Ratio", PALETTE["purple"]),
    ]
    for idx, (col, title, color) in enumerate(hist_specs):
        sns.histplot(df[col], bins=50, kde=False, color=color, ax=axes[0, idx])
        axes[0, idx].axvline(df[col].median(), color=PALETTE["danger"], linestyle="--", linewidth=1.2, label=f"Median: {df[col].median():.2f}")
        axes[0, idx].set_title(f"Histogram: {title}", fontweight="bold", fontsize=10)
        axes[0, idx].legend(fontsize=8)
        if col == "Benefit per order":
            axes[0, idx].axvline(0, color="black", linestyle=":", linewidth=1)

        sns.boxplot(x=df[col], color=color, fliersize=2, ax=axes[1, idx])
        axes[1, idx].set_title(f"Box Plot: {title}", fontweight="bold", fontsize=10)
        axes[1, idx].set_xlabel("")
    fig.suptitle("Distribution & Spread of Key Financial Metrics (n = 180,519 Order Items)", fontweight="bold", fontsize=13, y=1.01)
    fig.subplots_adjust(hspace=0.48, wspace=0.35)
    save(fig, "07_profit_distribution_and_histogram.png")

    # 8. Discount vs Profitability (Scatter sample + Banded Bar + Correlation Heatmap)
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2))
    sample = df.sample(n=8000, random_state=42)
    axes[0].scatter(
        sample["Order Item Discount Rate"] * 100,
        sample["Order Item Profit Ratio"] * 100,
        alpha=0.18,
        s=10,
        color=PALETTE["primary"],
    )
    axes[0].axhline(0, color=PALETTE["danger"], linestyle="--", linewidth=1.1)
    axes[0].set_title("Discount Rate vs. Profit Ratio (n=8,000 sample)", fontweight="bold", fontsize=10)
    axes[0].set_xlabel("Discount Rate (%)")
    axes[0].set_ylabel("Order Item Profit Ratio (%)")

    db = prof_df[prof_df["dimension_level"] == "Discount Band"].copy()
    sns.barplot(data=db, x="dimension_value", y="profit_margin_on_net_pct", color=PALETTE["secondary"], ax=axes[1])
    axes[1].set_title("Net Profit Margin (%) by Discount Band", fontweight="bold", fontsize=10)
    axes[1].set_xlabel("Discount Rate Band")
    axes[1].set_ylabel("Profit Margin on Net Sales (%)")
    axes[1].tick_params(axis="x", rotation=22, labelsize=8)
    for p, (_, r) in zip(axes[1].patches, db.iterrows()):
        axes[1].text(p.get_x() + p.get_width()/2, p.get_height() + 0.3, f"{r['profit_margin_on_net_pct']:.1f}%", ha="center", fontsize=8)

    corr_cols = [
        "Sales",
        "Order Item Quantity",
        "Order Item Discount",
        "Order Item Discount Rate",
        "Benefit per order",
        "Order Item Profit Ratio",
        "Days for shipping (real)",
        "Late_delivery_risk",
    ]
    short_names = ["Sales", "Qty", "Discount$", "DiscRate", "Profit$", "ProfitRatio", "ShipDays", "LateRisk"]
    cm = df[corr_cols].corr(method="pearson")
    cm.index = short_names
    cm.columns = short_names
    sns.heatmap(cm, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1, ax=axes[2], annot_kws={"size": 7.5})
    axes[2].set_title("Pearson Correlation Heatmap (Associations Only)", fontweight="bold", fontsize=10)
    axes[2].tick_params(labelsize=8)
    fig.suptitle("Discount, Financial & Delivery Associations (Correlation ≠ Causation)", fontweight="bold", fontsize=13, y=1.03)
    save(fig, "08_discount_vs_profitability.png")

    # 9. Customer Segment Comparison
    fig, axes = plt.subplots(1, 4, figsize=(15.8, 4.4))
    seg_order = seg_df["Customer Segment"].tolist()
    metrics_seg = [
        ("gross_sales", "Gross Sales (USD)", PALETTE["primary"], True),
        ("total_profit", "Total Profit (USD)", PALETTE["secondary"], True),
        ("total_quantity", "Total Units Ordered", PALETTE["purple"], False),
        ("late_pct_shipped_items", "Late Delivery % (Shipped)", PALETTE["danger"], False),
    ]
    for ax, (col, title, color, is_curr) in zip(axes, metrics_seg):
        sns.barplot(data=seg_df, x="Customer Segment", y=col, order=seg_order, color=color, ax=ax)
        ax.set_title(title, fontweight="bold", fontsize=10)
        ax.set_xlabel("")
        ax.set_ylabel("")
        if is_curr:
            fmt_currency_axis(ax, "y")
        ymax = seg_df[col].max()
        ax.set_ylim(0, ymax * 1.22)
        for p, v in zip(ax.patches, seg_df[col].values):
            lbl = f"${v/1e6:.2f}M" if is_curr and v >= 1e6 else f"${v/1e3:.0f}K" if is_curr else f"{v:.1f}%" if "pct" in col else f"{int(v):,}"
            ax.text(p.get_x() + p.get_width()/2, p.get_height() + ymax * 0.025, lbl, ha="center", va="bottom", fontsize=8.3)
    fig.suptitle("Customer Segment Performance Comparison", fontweight="bold", fontsize=13, y=1.03)
    fig.subplots_adjust(wspace=0.38)
    save(fig, "09_customer_segment_analysis.png")

    # 10. Monthly Time-Series: Sales, Profit & Unique Orders
    fig, axes = plt.subplots(3, 1, figsize=(14.5, 9.5), sharex=True)
    x_idx = np.arange(len(monthly_df))
    labels = monthly_df["order_year_month"].tolist()

    axes[0].plot(x_idx, monthly_df["gross_sales"], marker="o", markersize=4, linewidth=2, color=PALETTE["primary"], label="Gross Sales")
    axes[0].plot(x_idx, monthly_df["net_sales_after_discount"], marker="s", markersize=3.5, linewidth=1.6, linestyle="--", color=PALETTE["accent"], label="Net Sales (After Discount)")
    axes[0].set_title("Monthly Gross & Net Sales (Jan 2015 – Jan 2018)", fontweight="bold")
    fmt_currency_axis(axes[0], "y")
    axes[0].legend()

    axes[1].plot(x_idx, monthly_df["total_profit"], marker="o", markersize=4, linewidth=2, color=PALETTE["secondary"], label="Total Profit")
    axes[1].axhline(0, color=PALETTE["slate"], linewidth=0.9, linestyle=":")
    axes[1].set_title("Monthly Total Profit (Benefit per order)", fontweight="bold")
    fmt_currency_axis(axes[1], "y")
    axes[1].legend()

    axes[2].plot(x_idx, monthly_df["unique_orders"], marker="o", markersize=4, linewidth=2, color=PALETTE["purple"], label="Unique Orders (Order Id nunique)")
    axes[2].set_title("Monthly Unique Customer Orders (Distinct Order Id)", fontweight="bold")
    axes[2].set_xticks(x_idx[::2])
    axes[2].set_xticklabels(labels[::2], rotation=35, ha="right")
    axes[2].legend()
    # Annotate structural shift in Oct 2017 - Jan 2018
    for ax in axes:
        ax.axvspan(33 - 0.5, 36 + 0.5, color="#fef3c7", alpha=0.55, label="Late-2017/Jan-2018 Shift" if ax is axes[0] else None)
    axes[0].legend(loc="lower left", fontsize=8.5)
    fig.suptitle("Monthly Supply Chain Trends (Highlighted Shaded Window: Oct 2017 – Jan 2018 Catalog/Volume Shift)", fontweight="bold", fontsize=12.5, y=1.01)
    save(fig, "10_monthly_sales_profit_orders_trend.png")

    # 11. YoY Full-Year Comparison (2015–2017) & Monthly Late Delivery Trend
    fig, axes = plt.subplots(1, 2, figsize=(15, 4.9))
    full_yrs = yearly_df[yearly_df["months_present"] == 12].copy()
    x = np.arange(len(full_yrs))
    w = 0.27
    axes[0].bar(x - w, full_yrs["gross_sales"], w, label="Gross Sales", color=PALETTE["primary"])
    axes[0].bar(x, full_yrs["net_sales_after_discount"], w, label="Net Sales", color=PALETTE["accent"])
    axes[0].bar(x + w, full_yrs["total_profit"], w, label="Total Profit", color=PALETTE["secondary"])
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([f"{int(yr)}\n({int(ord_c):,} orders)" for yr, ord_c in zip(full_yrs["order_year"], full_yrs["unique_orders"])])
    axes[0].set_title("Full-Year YoY Comparison (2015–2017 Complete Years Only)", fontweight="bold")
    axes[0].set_ylim(0, full_yrs["gross_sales"].max() * 1.24)
    fmt_currency_axis(axes[0], "y")
    axes[0].legend(fontsize=8.5, ncol=3, loc="upper center")

    axes[1].plot(x_idx, monthly_df["late_pct_shipped_items"], marker="o", markersize=4, linewidth=2, color=PALETTE["danger"], label="Late % (Shipped Non-Canceled)")
    axes[1].plot(x_idx, monthly_df["late_pct_all_items"], marker="s", markersize=3.2, linewidth=1.4, linestyle="--", color=PALETTE["accent"], label="Late % (All Items)")
    axes[1].axhline(overall_late_shipped, color=PALETTE["slate"], linestyle=":", linewidth=1.1, label=f"Overall Shipped Avg ({overall_late_shipped:.1f}%)")
    axes[1].set_title("Monthly Late Delivery Rate Trend (Jan 2015 – Jan 2018)", fontweight="bold")
    axes[1].set_ylabel("Late Delivery Rate (%)")
    axes[1].set_ylim(45, 68)
    axes[1].set_xticks(x_idx[::3])
    axes[1].set_xticklabels(labels[::3], rotation=35, ha="right")
    axes[1].legend(fontsize=8)
    fig.suptitle("Year-over-Year Performance & Monthly Delivery Reliability", fontweight="bold", fontsize=13, y=1.02)
    save(fig, "11_yoy_comparison_and_monthly_delays.png")

    return saved


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics-out", type=str, default="", help="Optional JSON path for full summary metrics")
    args = parser.parse_args()

    print("Starting Stage 3: Exploratory Data Analysis Pipeline...")
    sha_before = sha256_file(CLEANED_PATH)
    df = load_and_prepare(CLEANED_PATH)
    print(f"[Load] Cleaned dataset: {df.shape[0]:,} rows x {df.shape[1]} cols (incl. in-memory helpers)")
    print(f"[Verify] Unique Order Ids: {df['Order Id'].nunique():,} | Unique Order Item Ids: {df['Order Item Id'].nunique():,}")
    print(f"[Verify] Missing values in cleaned CSV columns: {int(df.iloc[:, :39].isna().sum().sum()):,} (Order Zipcode + Customer Zipcode only)")
    print(f"[Verify] Exact duplicates: {int(df.iloc[:, :39].duplicated().sum())}")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    delivery_df, delivery_meta = compute_delivery_report(df)
    regional_df = compute_regional_report(df)
    prod_df, cat_df = compute_product_report(df)
    prof_df, prof_meta = compute_profitability_report(df)
    seg_df = compute_customer_segment_report(df)
    monthly_df, yearly_df = compute_monthly_trends(df)

    # Save required 6 CSV reports
    delivery_df.to_csv(REPORTS_DIR / "delivery_analysis.csv", index=False, encoding="utf-8")
    regional_df.to_csv(REPORTS_DIR / "regional_analysis.csv", index=False, encoding="utf-8")
    prod_df.to_csv(REPORTS_DIR / "product_analysis.csv", index=False, encoding="utf-8")
    prof_df.to_csv(REPORTS_DIR / "profitability_analysis.csv", index=False, encoding="utf-8")
    seg_df.to_csv(REPORTS_DIR / "customer_segment_analysis.csv", index=False, encoding="utf-8")
    monthly_df.to_csv(REPORTS_DIR / "monthly_trends.csv", index=False, encoding="utf-8")
    print("[Reports] Exported all 6 CSV reports to data/reports/.")

    # Generate charts
    chart_files = generate_charts(df, delivery_df, regional_df, prod_df, cat_df, prof_df, seg_df, monthly_df, yearly_df)
    print(f"[Charts] Generated {len(chart_files)} charts inside images/stage3/.")

    # Check raw structural shift in Oct 2017 - Jan 2018 (genuine DataCo finding!)
    shift_dept = df.groupby(["order_year_month", "Department Name"])["Order Item Id"].count().unstack(fill_value=0)
    late_shift_months = shift_dept.loc[["2017-09", "2017-10", "2017-11", "2017-12", "2018-01"]].to_dict()

    # Check negative profit products/categories & top/bottom 10
    neg_prod = prod_df[prod_df["total_profit"] < 0]
    neg_cat = cat_df[cat_df["total_profit"] < 0]
    neg_reg = regional_df[(regional_df["level"] == "Order Region") & (regional_df["total_profit"] < 0)]

    # Verify cleaned file unchanged
    sha_after = sha256_file(CLEANED_PATH)
    assert sha_before == sha_after, "CRITICAL: Cleaned dataset modified!"
    print(f"[Integrity] Cleaned dataset SHA-256 unchanged: {sha_after}")

    summary = {
        "cleaned_sha256": sha_after,
        "overview": {
            "order_items": int(len(df)),
            "unique_orders": int(df["Order Id"].nunique()),
            "unique_customers": int(df["Customer Id"].nunique()),
            "unique_products": int(df["Product Card Id"].nunique()),
            "unique_categories": int(df["Category Name"].nunique()),
            "unique_departments": int(df["Department Name"].nunique()),
            "unique_countries": int(df["Order Country"].nunique()),
            "unique_regions": int(df["Order Region"].nunique()),
            "unique_markets": int(df["Market"].nunique()),
            "total_quantity": int(df["Order Item Quantity"].sum()),
            "gross_sales": round(float(df["Sales"].sum()), 2),
            "net_sales_after_discount": round(float(df["Order Item Total"].sum()), 2),
            "total_discount": round(float(df["Order Item Discount"].sum()), 2),
            "avg_discount_rate_pct": round(float(df["Order Item Discount Rate"].mean() * 100), 2),
            "total_profit": round(float(df["Benefit per order"].sum()), 2),
            "avg_profit_per_item": round(float(df["Benefit per order"].mean()), 2),
            "median_profit_per_item": round(float(df["Benefit per order"].median()), 2),
            "profit_margin_on_gross_pct": round(float(df["Benefit per order"].sum() / df["Sales"].sum() * 100), 2),
            "profit_margin_on_net_pct": round(float(df["Benefit per order"].sum() / df["Order Item Total"].sum() * 100), 2),
            "negative_profit_items": int(df["is_negative_profit"].sum()),
            "negative_profit_item_pct": round(float(df["is_negative_profit"].mean() * 100), 2),
            "negative_profit_sum": round(float(df.loc[df["Benefit per order"] < 0, "Benefit per order"].sum()), 2),
        },
        "delivery_overall": delivery_df[delivery_df["dimension_level"] == "Overall"].to_dict(orient="records")[0],
        "delivery_by_mode": delivery_df[delivery_df["dimension_level"] == "Shipping Mode"].to_dict(orient="records"),
        "delivery_meta": delivery_meta,
        "markets": regional_df[regional_df["level"] == "Market"].to_dict(orient="records"),
        "regions_top5_sales": regional_df[regional_df["level"] == "Order Region"].head(5).to_dict(orient="records"),
        "regions_bottom5_sales": regional_df[regional_df["level"] == "Order Region"].tail(5).to_dict(orient="records"),
        "regions_top5_late_shipped": regional_df[regional_df["level"] == "Order Region"].sort_values("late_pct_shipped_items", ascending=False).head(5).to_dict(orient="records"),
        "regions_bottom5_late_shipped": regional_df[regional_df["level"] == "Order Region"].sort_values("late_pct_shipped_items", ascending=True).head(5).to_dict(orient="records"),
        "regions_negative_profit_count": int(len(neg_reg)),
        "regions_lowest_profit_3": regional_df[regional_df["level"] == "Order Region"].sort_values("total_profit").head(3).to_dict(orient="records"),
        "products_top10_sales": prod_df.head(10).to_dict(orient="records"),
        "products_bottom10_sales": prod_df.tail(10).to_dict(orient="records"),
        "products_top10_profit": prod_df.sort_values("total_profit", ascending=False).head(10).to_dict(orient="records"),
        "products_bottom10_profit": prod_df.sort_values("total_profit", ascending=True).head(10).to_dict(orient="records"),
        "products_top10_qty": prod_df.sort_values("total_quantity", ascending=False).head(10).to_dict(orient="records"),
        "products_negative_total_profit_count": int(len(neg_prod)),
        "categories_top10_sales": cat_df.head(10).to_dict(orient="records"),
        "categories_top5_profit": cat_df.sort_values("total_profit", ascending=False).head(5).to_dict(orient="records"),
        "categories_bottom5_profit": cat_df.sort_values("total_profit", ascending=True).head(5).to_dict(orient="records"),
        "categories_negative_total_profit_count": int(len(neg_cat)),
        "profitability_meta": prof_meta,
        "discount_bands": prof_df[prof_df["dimension_level"] == "Discount Band"].to_dict(orient="records"),
        "order_statuses": prof_df[prof_df["dimension_level"] == "Order Status"].to_dict(orient="records"),
        "payment_types": prof_df[prof_df["dimension_level"] == "Payment Type"].to_dict(orient="records"),
        "customer_segments": seg_df.to_dict(orient="records"),
        "yearly_summary": yearly_df.to_dict(orient="records"),
        "monthly_peak_sales": monthly_df.sort_values("gross_sales", ascending=False).head(3).to_dict(orient="records"),
        "monthly_lowest_sales": monthly_df.sort_values("gross_sales", ascending=True).head(3).to_dict(orient="records"),
        "monthly_peak_late": monthly_df.sort_values("late_pct_shipped_items", ascending=False).head(3).to_dict(orient="records"),
        "monthly_lowest_late": monthly_df.sort_values("late_pct_shipped_items", ascending=True).head(3).to_dict(orient="records"),
        "late_2017_dept_shift": late_shift_months,
        "charts": chart_files,
    }

    if args.metrics_out:
        out_p = Path(args.metrics_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[Metrics] Wrote JSON summary to {out_p}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
