"""
Renders 7 corporate-styled Power BI report page preview images inside images/stage6/
matching the exact PBIP 7-page layout, theme palette, verified KPIs, and slicers bar.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "data" / "reports" / "sql_business_results"
OUT_DIR = ROOT / "images" / "stage6"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1B365D"
BLUE = "#1D4ED8"
TEAL = "#0D9488"
SLATE = "#334155"
AMBER = "#D97706"
RED = "#DC2626"
PURPLE = "#6D28D9"
BG = "#F1F5F9"

plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": BG})


def fmt_curr(ax, axis="y"):
    fn = mtick.FuncFormatter(lambda v, _: f"${v/1e6:.1f}M" if abs(v) >= 1e6 else f"${v/1e3:.0f}K")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fn)


def new_page(title: str, subtitle: str):
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    axh = fig.add_axes([0.01, 0.915, 0.98, 0.075])
    axh.set_xlim(0, 1); axh.set_ylim(0, 1); axh.axis("off")
    axh.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor=NAVY, edgecolor="none"))
    axh.text(0.016, 0.62, f"POWER BI  |  {title}", fontsize=16, fontweight="bold", color="white", va="center")
    axh.text(0.016, 0.25, subtitle, fontsize=9.2, color="#E2E8F0", va="center")
    # Slicers strip
    axs = fig.add_axes([0.01, 0.848, 0.98, 0.052])
    axs.set_xlim(0, 1); axs.set_ylim(0, 1); axs.axis("off")
    for idx, lbl in enumerate(["Market: All", "Order Region: All", "Shipping Mode: All", "Customer Segment: All", "Order Date: 2015-01 – 2018-01*"]):
        x0 = idx * 0.201
        axs.add_patch(FancyBboxPatch((x0, 0.1), 0.19, 0.8, boxstyle="round,pad=0.01,rounding_size=0.03", facecolor="white", edgecolor="#CBD5E1"))
        axs.text(x0 + 0.095, 0.5, lbl, fontsize=8.8, fontweight="bold", color=NAVY, ha="center", va="center")
    return fig


def add_kpis(fig, items, y0=0.73, h=0.098):
    n = len(items)
    gap = 0.012
    w = (0.98 - gap * (n - 1)) / n
    for i, (lbl, val, col) in enumerate(items):
        x0 = 0.01 + i * (w + gap)
        axc = fig.add_axes([x0, y0, w, h])
        axc.set_xlim(0, 1); axc.set_ylim(0, 1); axc.axis("off")
        axc.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor="white", edgecolor="#CBD5E1"))
        axc.add_patch(plt.Rectangle((0, 0.88), 1, 0.12, color=col))
        axc.text(0.5, 0.65, lbl, fontsize=8, fontweight="bold", color="#475569", ha="center", va="center")
        axc.text(0.5, 0.30, val, fontsize=13.5 if n > 5 else 15.5, fontweight="bold", color="#10233F", ha="center", va="center")


def main():
    q_mkt = pd.read_csv(SQL_DIR / "4_2_sales_profit_by_market.csv")
    q_mode = pd.read_csv(SQL_DIR / "3_3_delivery_by_shipping_mode.csv")
    q_reg = pd.read_csv(SQL_DIR / "4_3_sales_profit_by_region.csv")
    q_dreg = pd.read_csv(SQL_DIR / "3_6_delivery_by_region.csv")
    q_mo = pd.read_csv(SQL_DIR / "6_1_monthly_sales_profit_orders.csv")
    q_yr = pd.read_csv(SQL_DIR / "6_2_yearly_summary_with_partial_flag.csv")
    q_top10s = pd.read_csv(SQL_DIR / "4_5_top10_products_by_sales.csv")
    q_top10p = pd.read_csv(SQL_DIR / "4_6_top10_products_by_profit.csv")
    q_cat = pd.read_csv(SQL_DIR / "4_4_sales_profit_by_category.csv").head(12)
    q_negp = pd.read_csv(SQL_DIR / "4_7_negative_profit_products.csv")
    q_disc = pd.read_csv(SQL_DIR / "4_8_discount_vs_profitability.csv")
    q_real = pd.read_csv(SQL_DIR / "8_1_order_status_revenue_realization.csv")
    q_seg = pd.read_csv(SQL_DIR / "5_1_customer_segment_summary.csv")
    q_coh = pd.read_csv(SQL_DIR / "7_5_repeat_customer_cohort_analysis.csv")
    q_fraud = pd.read_csv(SQL_DIR / "8_6_suspected_fraud_by_payment_type.csv")

    # 1. Executive Overview
    fig = new_page("EXECUTIVE OVERVIEW", "DataCo SMART Supply Chain (Jan 2015 – Jan 2018*)  •  180,519 order items  •  65,752 unique orders  •  *2018 = Jan only")
    add_kpis(fig, [
        ("GROSS SALES", "$36.78M", NAVY), ("NET SALES", "$33.05M", BLUE), ("TOTAL PROFIT", "$3.97M", TEAL),
        ("NET MARGIN", "12.00%", TEAL), ("UNIQUE ORDERS", "65,752", PURPLE), ("ORDER ITEMS", "180,519", SLATE),
        ("TOTAL UNITS", "384,079", AMBER), ("LATE % (SHIP)", "57.29%", RED),
    ])
    ax1 = fig.add_axes([0.055, 0.39, 0.42, 0.29], facecolor="white")
    xm = np.arange(len(q_mkt))
    ax1.bar(xm - 0.18, q_mkt["gross_sales"], 0.36, label="Gross Sales", color=NAVY)
    ax1.bar(xm + 0.18, q_mkt["total_profit"], 0.36, label="Total Profit", color=TEAL)
    ax1.set_xticks(xm); ax1.set_xticklabels(q_mkt["market"]); fmt_curr(ax1); ax1.legend(fontsize=8)
    ax1.set_title("Gross Sales & Total Profit by Market", fontweight="bold", color=NAVY); ax1.grid(axis="y", color="#E2E8F0")

    ax2 = fig.add_axes([0.55, 0.39, 0.42, 0.29], facecolor="white")
    ax2.bar(q_mode["shipping_mode"], q_mode["late_pct_shipped"], color=RED, width=0.52)
    ax2.set_ylim(0, 115); ax2.set_title("Late Delivery Rate (Shipped) by Mode", fontweight="bold", color=NAVY); ax2.grid(axis="y", color="#E2E8F0")
    for i, v in enumerate(q_mode["late_pct_shipped"]): ax2.text(i, v + 2, f"{v:.1f}%", ha="center", fontsize=8.5, fontweight="bold")

    ax3 = fig.add_axes([0.055, 0.055, 0.42, 0.27], facecolor="white")
    x = np.arange(len(q_mo)); ax3.plot(x, q_mo["gross_sales"], color=BLUE, lw=2); ax3.axvspan(33, 36, color="#FEF3C7", alpha=0.7)
    ax3.set_xticks(x[::6]); ax3.set_xticklabels(q_mo["year_month"].iloc[::6], rotation=15, fontsize=8); fmt_curr(ax3)
    ax3.set_title("Monthly Gross Sales Trend (Shaded: Oct 2017–Jan 2018*)", fontweight="bold", color=NAVY); ax3.grid(color="#E2E8F0")

    ax4 = fig.add_axes([0.55, 0.055, 0.42, 0.27], facecolor="white")
    ax4.barh(["Canceled", "On Time", "Advance", "Late Delivery"], [7754, 32196, 41592, 98977], color=[SLATE, BLUE, TEAL, RED])
    ax4.set_title("Delivery Status Summary (Order Items)", fontweight="bold", color=NAVY); ax4.grid(axis="x", color="#E2E8F0")
    fig.savefig(OUT_DIR / "01_executive_overview.png", dpi=130); plt.close(fig)

    # 2. Delivery Performance
    fig = new_page("DELIVERY PERFORMANCE", "Shipped denominator excludes 7,754 canceled/suspected-fraud items  •  First Class = 100.0% late  •  Second Class = 79.8% late")
    add_kpis(fig, [
        ("LATE % (SHIPPED)", "57.29%", RED), ("EXACT ON-TIME % (SHIP)", "18.64%", BLUE), ("ADVANCE % (EARLY)", "24.07%", TEAL),
        ("ACTUAL DAYS (SHIP)", "3.50", NAVY), ("AVG DELAY (DAYS)", "+0.565", AMBER),
    ])
    order_m = ["Same Day", "First Class", "Second Class", "Standard Class"]
    qm = q_mode.set_index("shipping_mode").loc[order_m].reset_index()
    ax1 = fig.add_axes([0.055, 0.39, 0.42, 0.29], facecolor="white"); x = np.arange(4)
    ax1.bar(x - 0.18, qm["avg_scheduled_days"], 0.36, label="Scheduled", color=BLUE)
    ax1.bar(x + 0.18, qm["avg_actual_days_shipped"], 0.36, label="Actual (Shipped)", color=RED)
    ax1.set_xticks(x); ax1.set_xticklabels(order_m); ax1.legend(); ax1.set_title("Scheduled vs. Actual Shipping Days", fontweight="bold", color=NAVY); ax1.grid(axis="y", color="#E2E8F0")

    ax2 = fig.add_axes([0.56, 0.39, 0.41, 0.29], facecolor="white")
    dr = q_dreg.sort_values("late_pct_shipped", ascending=False).head(12)
    ax2.barh(dr["order_region"][::-1], dr["late_pct_shipped"][::-1], color=RED); ax2.set_xlim(54, 62)
    ax2.set_title("Top 12 Highest-Delay Order Regions (Late % Shipped)", fontweight="bold", color=NAVY); ax2.grid(axis="x", color="#E2E8F0"); ax2.tick_params(axis="y", labelsize=8)

    ax3 = fig.add_axes([0.055, 0.055, 0.42, 0.27], facecolor="white")
    xm = np.arange(len(q_mo)); ax3.plot(xm, q_mo["late_pct_shipped"], color=RED, lw=2, marker="o", ms=3)
    ax3.axhline(57.29, color=SLATE, ls="--", lw=1); ax3.set_ylim(50, 63)
    ax3.set_xticks(xm[::6]); ax3.set_xticklabels(q_mo["year_month"].iloc[::6], rotation=15, fontsize=8)
    ax3.set_title("Monthly Late Delivery Rate Trend (Shipped)", fontweight="bold", color=NAVY); ax3.grid(color="#E2E8F0")

    ax4 = fig.add_axes([0.56, 0.055, 0.41, 0.27], facecolor="white")
    ax4.bar(order_m, qm["late_items"], color=RED, label="Late")
    ax4.bar(order_m, qm["on_time_items"], bottom=qm["late_items"], color=BLUE, label="On Time")
    ax4.bar(order_m, qm["advance_items"], bottom=qm["late_items"] + qm["on_time_items"], color=TEAL, label="Advance")
    ax4.legend(fontsize=8); ax4.set_title("Late vs. On-Time vs. Advance Items by Mode", fontweight="bold", color=NAVY); ax4.grid(axis="y", color="#E2E8F0")
    fig.savefig(OUT_DIR / "02_delivery_performance.png", dpi=130); plt.close(fig)

    # 3. Regional Performance
    fig = new_page("REGIONAL PERFORMANCE", "5 Markets & 23 Order Regions  •  Note: Rolling Market coverage by calendar month  •  0 regions net-negative")
    ax1 = fig.add_axes([0.055, 0.46, 0.42, 0.34], facecolor="white")
    ax1.bar(q_mkt["market"], q_mkt["gross_sales"], color=NAVY, width=0.55); fmt_curr(ax1)
    ax1.set_title("Gross Sales by Market (USD)", fontweight="bold", color=NAVY); ax1.grid(axis="y", color="#E2E8F0")

    ax2 = fig.add_axes([0.56, 0.46, 0.41, 0.34], facecolor="white")
    top_r = q_reg.head(12)
    ax2.barh(top_r["order_region"][::-1], top_r["gross_sales"][::-1], color=BLUE); fmt_curr(ax2, "x")
    ax2.set_title("Top 12 Order Regions by Gross Sales", fontweight="bold", color=NAVY); ax2.grid(axis="x", color="#E2E8F0"); ax2.tick_params(axis="y", labelsize=8)

    ax3 = fig.add_axes([0.055, 0.06, 0.42, 0.33], facecolor="white")
    ax3.barh(top_r["order_region"][::-1], top_r["total_profit"][::-1], color=TEAL); fmt_curr(ax3, "x")
    ax3.set_title("Top 12 Order Regions by Total Profit", fontweight="bold", color=NAVY); ax3.grid(axis="x", color="#E2E8F0"); ax3.tick_params(axis="y", labelsize=8)

    ax4 = fig.add_axes([0.56, 0.06, 0.41, 0.33], facecolor="white")
    ax4.scatter(q_dreg.merge(q_reg, on="order_region")["late_pct_shipped"], q_dreg.merge(q_reg, on="order_region")["net_profit_margin_pct"], s=80, color=PURPLE, alpha=0.8)
    ax4.axvline(57.29, color=SLATE, ls="--", lw=1); ax4.set_xlabel("Late Delivery % (Shipped)"); ax4.set_ylabel("Net Profit Margin (%)")
    ax4.set_title("Region Late % vs. Net Profit Margin (All 23 Regions)", fontweight="bold", color=NAVY); ax4.grid(color="#E2E8F0")
    fig.savefig(OUT_DIR / "03_regional_performance.png", dpi=130); plt.close(fig)

    # 4. Product Performance
    fig = new_page("PRODUCT PERFORMANCE", "118 SKUs across 50 Category Names  •  Top 10 SKUs = 89.98% of gross sales  •  3 SKUs negative cumulative profit")
    short = lambda s: s[:32] + "…" if len(s) > 33 else s
    ax1 = fig.add_axes([0.14, 0.46, 0.34, 0.34], facecolor="white")
    ax1.barh([short(n) for n in q_top10s["product_name"]][::-1], q_top10s["gross_sales"][::-1], color=NAVY); fmt_curr(ax1, "x")
    ax1.set_title("Top 10 Products by Gross Sales", fontweight="bold", color=NAVY); ax1.tick_params(axis="y", labelsize=7.5); ax1.grid(axis="x", color="#E2E8F0")

    ax2 = fig.add_axes([0.62, 0.46, 0.35, 0.34], facecolor="white")
    ax2.barh([short(n) for n in q_top10p["product_name"]][::-1], q_top10p["total_profit"][::-1], color=TEAL); fmt_curr(ax2, "x")
    ax2.set_title("Top 10 Products by Total Profit", fontweight="bold", color=NAVY); ax2.tick_params(axis="y", labelsize=7.5); ax2.grid(axis="x", color="#E2E8F0")

    ax3 = fig.add_axes([0.14, 0.06, 0.34, 0.33], facecolor="white")
    yc = np.arange(len(q_cat))
    ax3.barh(yc + 0.18, q_cat["gross_sales"][::-1], 0.35, color=BLUE, label="Sales")
    ax3.barh(yc - 0.18, q_cat["total_profit"][::-1], 0.35, color=TEAL, label="Profit")
    ax3.set_yticks(yc); ax3.set_yticklabels(q_cat["category_name"][::-1], fontsize=7.5); fmt_curr(ax3, "x"); ax3.legend(fontsize=8)
    ax3.set_title("Top 12 Categories: Sales vs. Profit", fontweight="bold", color=NAVY); ax3.grid(axis="x", color="#E2E8F0")

    ax4 = fig.add_axes([0.62, 0.06, 0.35, 0.33], facecolor="white")
    ax4.barh([short(n) for n in q_negp["product_name"]], q_negp["total_profit"], color=RED)
    ax4.axvline(0, color="black", lw=1); ax4.set_title("All 3 Loss-Making Products (Negative Cumulative Profit)", fontweight="bold", color=NAVY)
    ax4.tick_params(axis="y", labelsize=8); ax4.grid(axis="x", color="#E2E8F0")
    fig.savefig(OUT_DIR / "04_product_performance.png", dpi=130); plt.close(fig)

    # 5. Profitability Analysis
    fig = new_page("PROFITABILITY ANALYSIS", "18.71% loss-making items (-$3.88M)  •  Discount association != causation  •  100% fraud/canceled on TRANSFER")
    add_kpis(fig, [
        ("GROSS SALES", "$36.78M", NAVY), ("NET SALES", "$33.05M", BLUE), ("TOTAL PROFIT", "$3.97M", TEAL),
        ("NET MARGIN", "12.00%", TEAL), ("LOSS-MAKING ITEMS", "18.71%", RED),
    ])
    ax1 = fig.add_axes([0.055, 0.39, 0.42, 0.29], facecolor="white"); xd = np.arange(len(q_disc))
    ax1.bar(xd - 0.18, q_disc["gross_sales"], 0.36, label="Gross Sales", color=NAVY)
    ax1.bar(xd + 0.18, q_disc["net_sales"], 0.36, label="Net Sales", color=BLUE)
    ax1.set_xticks(xd); ax1.set_xticklabels([s.split(". ", 1)[1] for s in q_disc["discount_band"]], rotation=15, fontsize=7.5); fmt_curr(ax1); ax1.legend(fontsize=8)
    ax1.set_title("Gross vs. Net Sales by Discount Band", fontweight="bold", color=NAVY); ax1.grid(axis="y", color="#E2E8F0")

    ax2 = fig.add_axes([0.55, 0.39, 0.42, 0.29], facecolor="white")
    ax2.bar(xd - 0.18, q_disc["gross_profit_margin_pct"], 0.36, label="Gross Margin %", color=AMBER)
    ax2.bar(xd + 0.18, q_disc["net_profit_margin_pct"], 0.36, label="Net Margin %", color=TEAL)
    ax2.set_xticks(xd); ax2.set_xticklabels([s.split(". ", 1)[1] for s in q_disc["discount_band"]], rotation=15, fontsize=7.5); ax2.set_ylim(0, 16); ax2.legend(fontsize=8)
    ax2.set_title("Gross vs. Net Margin by Discount Band", fontweight="bold", color=NAVY); ax2.grid(axis="y", color="#E2E8F0")

    ax3 = fig.add_axes([0.08, 0.055, 0.395, 0.27], facecolor="white")
    ax3.barh(q_real["order_status"], q_real["gross_sales"], color=NAVY); fmt_curr(ax3, "x"); ax3.tick_params(axis="y", labelsize=7.5)
    ax3.set_title("Gross Sales by Order Status (Realized vs. Open vs. Fraud)", fontweight="bold", color=NAVY); ax3.grid(axis="x", color="#E2E8F0")

    ax4 = fig.add_axes([0.55, 0.055, 0.42, 0.27], facecolor="white")
    ax4.bar(q_seg["customer_segment"], q_seg["net_profit_margin_pct"], color=TEAL, width=0.5); ax4.set_ylim(0, 15)
    for i, v in enumerate(q_seg["net_profit_margin_pct"]): ax4.text(i, v + 0.3, f"{v:.2f}%", ha="center", fontweight="bold", fontsize=9)
    ax4.set_title("Net Profit Margin by Customer Segment", fontweight="bold", color=NAVY); ax4.grid(axis="y", color="#E2E8F0")
    fig.savefig(OUT_DIR / "05_profitability_analysis.png", dpi=130); plt.close(fig)

    # 6. Customer Analysis
    fig = new_page("CUSTOMER ANALYSIS", "Consumer / Corporate / Home Office  •  True order-level AOV  •  Repeat customers (4+ orders) = 78.25% of gross sales")
    add_kpis(fig, [
        ("UNIQUE CUSTOMERS", "20,652", NAVY), ("UNIQUE ORDERS", "65,752", PURPLE),
        ("AVG ORDER VALUE (GROSS)", "$559.45", BLUE), ("AVG PROFIT / ORDER", "$60.33", TEAL),
    ])
    ax1 = fig.add_axes([0.055, 0.39, 0.42, 0.29], facecolor="white"); xs = np.arange(3)
    ax1.bar(xs - 0.18, q_seg["gross_sales"], 0.36, label="Gross Sales", color=NAVY)
    ax1.bar(xs + 0.18, q_seg["total_profit"], 0.36, label="Total Profit", color=TEAL)
    ax1.set_xticks(xs); ax1.set_xticklabels(q_seg["customer_segment"]); fmt_curr(ax1); ax1.legend(fontsize=8)
    ax1.set_title("Revenue & Profit by Customer Segment", fontweight="bold", color=NAVY); ax1.grid(axis="y", color="#E2E8F0")

    ax2 = fig.add_axes([0.55, 0.39, 0.42, 0.29], facecolor="white")
    ax2.bar(q_coh["frequency_tier"], q_coh["gross_sales"], color=BLUE, width=0.55); fmt_curr(ax2)
    ax2.tick_params(axis="x", rotation=10, labelsize=8.2)
    ax2.set_title("Gross Sales by Repeat Frequency Cohort", fontweight="bold", color=NAVY); ax2.grid(axis="y", color="#E2E8F0")

    ax3 = fig.add_axes([0.055, 0.055, 0.42, 0.27], facecolor="white")
    ax3.bar(q_seg["customer_segment"], q_seg["avg_order_value_gross"], color=PURPLE, width=0.5); ax3.set_ylim(500, 580)
    for i, v in enumerate(q_seg["avg_order_value_gross"]): ax3.text(i, v + 2, f"${v:.2f}", ha="center", fontweight="bold", fontsize=9)
    ax3.set_title("True Order-Level AOV (Gross) by Segment", fontweight="bold", color=NAVY); ax3.grid(axis="y", color="#E2E8F0")

    ax4 = fig.add_axes([0.55, 0.055, 0.42, 0.27], facecolor="white")
    ax4.bar(q_fraud["payment_type"], q_fraud["suspected_fraud_pct"], color=RED, width=0.5)
    for i, v in enumerate(q_fraud["suspected_fraud_pct"]): ax4.text(i, v + 0.25, f"{v:.2f}%", ha="center", fontweight="bold", fontsize=9)
    ax4.set_ylim(0, 10.5); ax4.set_title("Suspected Fraud % by Payment Type (100% on TRANSFER)", fontweight="bold", color=NAVY); ax4.grid(axis="y", color="#E2E8F0")
    fig.savefig(OUT_DIR / "06_customer_analysis.png", dpi=130); plt.close(fig)

    # 7. Time-Series Analysis
    fig = new_page("TIME-SERIES ANALYSIS", "WARNING: 2018 contains January ONLY (partial year)  •  Oct 2017–Jan 2018 reflects catalog shift to lower-priced single-item SKUs")
    add_kpis(fig, [
        ("GROSS SALES", "$36.78M", NAVY), ("TOTAL PROFIT", "$3.97M", TEAL),
        ("UNIQUE ORDERS", "65,752", PURPLE), ("2017 vs 2016 SALES", "-4.0%", AMBER),
    ])
    x = np.arange(len(q_mo))
    ax1 = fig.add_axes([0.055, 0.39, 0.42, 0.29], facecolor="white")
    ax1.plot(x, q_mo["gross_sales"], color=NAVY, lw=2, label="Gross Sales")
    ax1.plot(x, q_mo["net_sales"], color=AMBER, ls="--", lw=1.6, label="Net Sales")
    ax1.axvspan(33, 36, color="#FEF3C7", alpha=0.7); fmt_curr(ax1); ax1.legend(fontsize=8)
    ax1.set_xticks(x[::6]); ax1.set_xticklabels(q_mo["year_month"].iloc[::6], rotation=15, fontsize=8)
    ax1.set_title("Monthly Gross & Net Sales (*2018 Jan Only)", fontweight="bold", color=NAVY); ax1.grid(color="#E2E8F0")

    ax2 = fig.add_axes([0.55, 0.39, 0.42, 0.29], facecolor="white")
    ax2.plot(x, q_mo["total_profit"], color=TEAL, lw=2, marker="o", ms=3)
    ax2.axvspan(33, 36, color="#FEF3C7", alpha=0.7); fmt_curr(ax2)
    ax2.set_xticks(x[::6]); ax2.set_xticklabels(q_mo["year_month"].iloc[::6], rotation=15, fontsize=8)
    ax2.set_title("Monthly Total Profit Trend (USD)", fontweight="bold", color=NAVY); ax2.grid(color="#E2E8F0")

    ax3 = fig.add_axes([0.055, 0.055, 0.42, 0.27], facecolor="white")
    ax3.plot(x, q_mo["unique_orders"], color=PURPLE, lw=2, marker="o", ms=3)
    ax3.axvspan(33, 36, color="#FEF3C7", alpha=0.7)
    ax3.set_xticks(x[::6]); ax3.set_xticklabels(q_mo["year_month"].iloc[::6], rotation=15, fontsize=8)
    ax3.set_title("Monthly Unique Orders (Distinct Order Id)", fontweight="bold", color=NAVY); ax3.grid(color="#E2E8F0")

    ax4 = fig.add_axes([0.55, 0.055, 0.42, 0.27], facecolor="white")
    qy = q_yr[q_yr["months_present"] == 12]; xy = np.arange(len(qy))
    ax4.bar(xy - 0.18, qy["gross_sales"], 0.36, label="Gross Sales", color=NAVY)
    ax4.bar(xy + 0.18, qy["total_profit"], 0.36, label="Total Profit", color=TEAL)
    ax4.set_xticks(xy); ax4.set_xticklabels([f"{int(r['order_year'])}\n({int(r['unique_orders']):,} orders)" for _, r in qy.iterrows()])
    fmt_curr(ax4); ax4.legend(fontsize=8); ax4.set_title("Complete Full-Year YoY (2015–2017; *2018 Excluded)", fontweight="bold", color=NAVY); ax4.grid(axis="y", color="#E2E8F0")
    fig.savefig(OUT_DIR / "07_time_series_analysis.png", dpi=130); plt.close(fig)

    print("[OK] Generated 7 Power BI page preview PNGs in images/stage6/")


if __name__ == "__main__":
    main()
