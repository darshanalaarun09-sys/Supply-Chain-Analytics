"""
Generates high-resolution executive preview images in images/stage5/ depicting the
layout, KPIs, and charts of excel/Supply_Chain_Analytics.xlsx using the exact
verified dataset tables from Stages 3–5.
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
OUT_DIR = ROOT / "images" / "stage5"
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


def draw_executive_summary_preview():
    q_mkt = pd.read_csv(SQL_DIR / "4_2_sales_profit_by_market.csv")
    q_mode = pd.read_csv(SQL_DIR / "3_3_delivery_by_shipping_mode.csv")
    q_mo = pd.read_csv(SQL_DIR / "6_1_monthly_sales_profit_orders.csv")
    q_seg = pd.read_csv(SQL_DIR / "5_1_customer_segment_summary.csv")

    fig = plt.figure(figsize=(16, 10), facecolor=BG)
    # Header bar
    axh = fig.add_axes([0.01, 0.915, 0.98, 0.075])
    axh.set_xlim(0, 1); axh.set_ylim(0, 1); axh.axis("off")
    axh.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor=NAVY, edgecolor="none"))
    axh.text(0.018, 0.62, "SUPPLY CHAIN ANALYTICS & OPTIMIZATION  |  EXECUTIVE SUMMARY", fontsize=17, fontweight="bold", color="white", va="center")
    axh.text(0.018, 0.25, "DataCo SMART Supply Chain (Jan 2015 – Jan 2018*)  •  180,519 order items  •  65,752 unique orders  •  *2018 = Jan only", fontsize=9.5, color="#E2E8F0", va="center")

    # 8 KPI Cards (2 rows x 4)
    kpis = [
        ("TOTAL GROSS SALES", "$36,784,735.01", "Before discounts (all statuses)", NAVY),
        ("TOTAL NET SALES", "$33,054,402.38", "After $3.73M discounts", BLUE),
        ("TOTAL PROFIT", "$3,966,902.97", "Sum of Benefit per order", TEAL),
        ("NET PROFIT MARGIN", "12.00%", "Gross margin: 10.78%", TEAL),
        ("UNIQUE ORDERS", "65,752", "Distinct Order Id (avg 2.75 items)", PURPLE),
        ("TOTAL ORDER ITEMS", "180,519", "Row-level Order Item Id count", SLATE),
        ("TOTAL UNITS SOLD", "384,079", "Sum of Order Item Quantity", AMBER),
        ("LATE DELIVERY % (SHIPPED)", "57.29%", "54.83% across all 180,519 items", RED),
    ]
    for i, (lbl, val, sub, col) in enumerate(kpis):
        row = i // 4
        c = i % 4
        x0 = 0.02 + c * 0.242
        y0 = 0.805 - row * 0.11
        axc = fig.add_axes([x0, y0, 0.228, 0.095])
        axc.set_xlim(0, 1); axc.set_ylim(0, 1); axc.axis("off")
        axc.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.01,rounding_size=0.04", facecolor="white", edgecolor="#CBD5E1", linewidth=1))
        axc.add_patch(plt.Rectangle((0, 0.90), 1, 0.10, color=col))
        axc.text(0.5, 0.72, lbl, fontsize=8.5, fontweight="bold", color="#475569", ha="center", va="center")
        axc.text(0.5, 0.43, val, fontsize=15.5, fontweight="bold", color="#10233F", ha="center", va="center")
        axc.text(0.5, 0.16, sub, fontsize=7.5, style="italic", color="#64748B", ha="center", va="center")

    # Filter / Slicer indicator strip
    axs = fig.add_axes([0.02, 0.635, 0.96, 0.042])
    axs.set_xlim(0, 1); axs.set_ylim(0, 1); axs.axis("off")
    axs.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="#E2E8F0", edgecolor="#CBD5E1"))
    axs.text(0.012, 0.5, "INTERACTIVE CONTROLS:  [ Market: All v ]   [ Order Region: All v ]   [ Shipping Mode: All v ]   [ Customer Segment: All v ]   —   Live PivotTable + 4 Slicers on Excel Sheet",
             fontsize=9.2, fontweight="bold", color=NAVY, va="center")

    # 2x2 Chart grid
    ax1 = fig.add_axes([0.055, 0.355, 0.41, 0.245], facecolor="white")
    ax1.bar(q_mkt["market"], q_mkt["gross_sales"], color=NAVY, width=0.58)
    ax1.set_title("Gross Sales by Market (USD)", fontweight="bold", fontsize=11, color=NAVY)
    fmt_curr(ax1, "y"); ax1.grid(axis="y", color="#E2E8F0"); ax1.set_axisbelow(True)
    for i, v in enumerate(q_mkt["gross_sales"]):
        ax1.text(i, v + 220000, f"${v/1e6:.2f}M", ha="center", fontsize=8.5, fontweight="bold")
    ax1.set_ylim(0, q_mkt["gross_sales"].max() * 1.18)

    ax2 = fig.add_axes([0.55, 0.355, 0.42, 0.245], facecolor="white")
    ax2.bar(q_mode["shipping_mode"], q_mode["late_pct_shipped"], color=RED, width=0.55)
    ax2.set_title("Late Delivery % (Shipped) by Shipping Mode", fontweight="bold", fontsize=11, color=NAVY)
    ax2.set_ylim(0, 118); ax2.set_ylabel("% Late"); ax2.grid(axis="y", color="#E2E8F0"); ax2.set_axisbelow(True)
    for i, v in enumerate(q_mode["late_pct_shipped"]):
        ax2.text(i, v + 2.5, f"{v:.1f}%", ha="center", fontsize=8.5, fontweight="bold")

    ax3 = fig.add_axes([0.055, 0.055, 0.41, 0.235], facecolor="white")
    x = np.arange(len(q_mo))
    ax3.plot(x, q_mo["gross_sales"], color=BLUE, linewidth=2.2, marker="o", markersize=3)
    ax3.axvspan(33, 36, color="#FEF3C7", alpha=0.7)
    ax3.set_title("Monthly Gross Sales Trend (Shaded: Oct 2017–Jan 2018* Shift)", fontweight="bold", fontsize=10.5, color=NAVY)
    fmt_curr(ax3, "y"); ax3.grid(color="#E2E8F0")
    ax3.set_xticks(x[::6]); ax3.set_xticklabels(q_mo["year_month"].iloc[::6], rotation=20, fontsize=8)

    ax4 = fig.add_axes([0.55, 0.055, 0.42, 0.235], facecolor="white")
    xs = np.arange(len(q_seg)); w = 0.35
    ax4.bar(xs - w/2, q_seg["gross_sales"], w, label="Gross Sales", color=NAVY)
    ax4.bar(xs + w/2, q_seg["total_profit"], w, label="Total Profit", color=TEAL)
    ax4.set_xticks(xs); ax4.set_xticklabels(q_seg["customer_segment"])
    ax4.set_title("Gross Sales vs. Total Profit by Customer Segment", fontweight="bold", fontsize=11, color=NAVY)
    fmt_curr(ax4, "y"); ax4.legend(fontsize=8.5); ax4.grid(axis="y", color="#E2E8F0"); ax4.set_axisbelow(True)

    fig.savefig(OUT_DIR / "01_executive_summary_preview.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def draw_delivery_regional_preview():
    q_mode = pd.read_csv(SQL_DIR / "3_3_delivery_by_shipping_mode.csv")
    q_reg = pd.read_csv(SQL_DIR / "4_3_sales_profit_by_region.csv").head(12)
    q_dreg = pd.read_csv(SQL_DIR / "3_6_delivery_by_region.csv")
    late_map = dict(zip(q_dreg["order_region"], q_dreg["late_pct_shipped"]))

    fig, axes = plt.subplots(2, 2, figsize=(15.5, 9.2), facecolor=BG)
    fig.suptitle("EXCEL WORKBOOK PREVIEW: DELIVERY & REGIONAL ANALYSIS SHEETS", fontsize=14, fontweight="bold", color=NAVY, y=0.98)

    order_m = ["Same Day", "First Class", "Second Class", "Standard Class"]
    qm = q_mode.set_index("shipping_mode").loc[order_m].reset_index()
    x = np.arange(4); w = 0.35
    axes[0, 0].bar(x - w/2, qm["avg_scheduled_days"], w, label="Scheduled Days", color=BLUE)
    axes[0, 0].bar(x + w/2, qm["avg_actual_days_shipped"], w, label="Actual Days (Shipped)", color=RED)
    axes[0, 0].set_xticks(x); axes[0, 0].set_xticklabels(order_m)
    axes[0, 0].set_title("Scheduled vs. Actual Shipping Days", fontweight="bold", color=NAVY)
    axes[0, 0].legend(); axes[0, 0].grid(axis="y", color="#E2E8F0")

    status_lbls = ["Late delivery", "Advance shipping", "Shipping on time", "Shipping canceled"]
    status_vals = [98977, 41592, 32196, 7754]
    axes[0, 1].barh(status_lbls[::-1], status_vals[::-1], color=[SLATE, BLUE, TEAL, RED])
    axes[0, 1].set_title("Delivery Status Distribution (180,519 Items)", fontweight="bold", color=NAVY)
    axes[0, 1].grid(axis="x", color="#E2E8F0")

    axes[1, 0].barh(q_reg["order_region"][::-1], q_reg["total_profit"][::-1], color=TEAL)
    axes[1, 0].set_title("Top 12 Order Regions by Total Profit (USD)", fontweight="bold", color=NAVY)
    fmt_curr(axes[1, 0], "x"); axes[1, 0].grid(axis="x", color="#E2E8F0")

    dreg_s = q_dreg.sort_values("late_pct_shipped", ascending=True)
    cols = [RED if v > 57.29 else TEAL for v in dreg_s["late_pct_shipped"]]
    axes[1, 1].barh(dreg_s["order_region"], dreg_s["late_pct_shipped"], color=cols)
    axes[1, 1].axvline(57.29, color=SLATE, linestyle="--", linewidth=1.2, label="Shipped Avg (57.29%)")
    axes[1, 1].set_xlim(48, 62); axes[1, 1].tick_params(axis="y", labelsize=7.5)
    axes[1, 1].set_title("Late Delivery % (Shipped) — All 23 Regions", fontweight="bold", color=NAVY)
    axes[1, 1].legend(fontsize=8); axes[1, 1].grid(axis="x", color="#E2E8F0")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(OUT_DIR / "02_delivery_regional_preview.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def draw_product_profit_trends_preview():
    q_top10 = pd.read_csv(SQL_DIR / "4_5_top10_products_by_sales.csv")
    q_disc = pd.read_csv(SQL_DIR / "4_8_discount_vs_profitability.csv")
    q_yr = pd.read_csv(SQL_DIR / "6_2_yearly_summary_with_partial_flag.csv")
    q_coh = pd.read_csv(SQL_DIR / "7_5_repeat_customer_cohort_analysis.csv")

    fig, axes = plt.subplots(2, 2, figsize=(15.5, 9.2), facecolor=BG)
    fig.suptitle("EXCEL WORKBOOK PREVIEW: PRODUCT, PROFITABILITY, COHORTS & YEARLY TRENDS", fontsize=13.5, fontweight="bold", color=NAVY, y=0.98)

    short = lambda s: s[:32] + "…" if len(s) > 33 else s
    axes[0, 0].barh([short(n) for n in q_top10["product_name"]][::-1], q_top10["gross_sales"][::-1], color=NAVY)
    axes[0, 0].set_title("Top 10 Products by Gross Sales (89.98% Share)", fontweight="bold", color=NAVY)
    fmt_curr(axes[0, 0], "x"); axes[0, 0].tick_params(axis="y", labelsize=8); axes[0, 0].grid(axis="x", color="#E2E8F0")

    xd = np.arange(len(q_disc)); w = 0.36
    axes[0, 1].bar(xd - w/2, q_disc["gross_profit_margin_pct"], w, label="Gross Margin %", color=AMBER)
    axes[0, 1].bar(xd + w/2, q_disc["net_profit_margin_pct"], w, label="Net Margin %", color=TEAL)
    axes[0, 1].set_xticks(xd); axes[0, 1].set_xticklabels([s.split(". ", 1)[1] for s in q_disc["discount_band"]], rotation=18, ha="right", fontsize=8)
    axes[0, 1].set_ylim(0, 16); axes[0, 1].legend(); axes[0, 1].set_title("Gross vs. Net Margin by Discount Band", fontweight="bold", color=NAVY)
    axes[0, 1].grid(axis="y", color="#E2E8F0")

    axes[1, 0].bar(q_coh["frequency_tier"], q_coh["gross_sales"], color=BLUE, width=0.55)
    axes[1, 0].set_title("Gross Sales by Customer Frequency Cohort", fontweight="bold", color=NAVY)
    axes[1, 0].tick_params(axis="x", rotation=12, labelsize=8.3); fmt_curr(axes[1, 0], "y"); axes[1, 0].grid(axis="y", color="#E2E8F0")

    xy = np.arange(3)
    qy = q_yr[q_yr["months_present"] == 12]
    axes[1, 1].bar(xy - 0.27, qy["gross_sales"], 0.27, label="Gross Sales", color=NAVY)
    axes[1, 1].bar(xy, qy["net_sales"], 0.27, label="Net Sales", color=BLUE)
    axes[1, 1].bar(xy + 0.27, qy["total_profit"], 0.27, label="Total Profit", color=TEAL)
    axes[1, 1].set_xticks(xy); axes[1, 1].set_xticklabels([f"{int(r['order_year'])}\n({int(r['unique_orders']):,} orders)" for _, r in qy.iterrows()])
    axes[1, 1].set_ylim(0, qy["gross_sales"].max() * 1.25)
    axes[1, 1].set_title("Full-Year Comparison (2015–2017; *2018 Jan-Only Excluded)", fontweight="bold", color=NAVY)
    fmt_curr(axes[1, 1], "y"); axes[1, 1].legend(ncol=3, loc="upper center", fontsize=8); axes[1, 1].grid(axis="y", color="#E2E8F0")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(OUT_DIR / "03_product_profit_trends_preview.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def main():
    draw_executive_summary_preview()
    draw_delivery_regional_preview()
    draw_product_profit_trends_preview()
    print("[OK] Generated 3 dashboard preview images in images/stage5/")


if __name__ == "__main__":
    main()
