"""
Stage 5: Excel Business Analysis & Interactive Dashboard Builder
Project: Supply Chain Analytics & Optimization

Builds:
    excel/Supply_Chain_Analytics.xlsx

8 Worksheets:
    1. Executive Summary      — KPI cards, interactive controls slot, executive charts & findings
    2. Delivery Analysis      — Status, shipping modes, 23 regions, monthly trends, charts
    3. Regional Analysis      — Markets & 23 regions performance, conditional formatting, charts
    4. Product Analysis       — Top 10 sales/profit, Bottom 10 sales, 3 loss SKUs, 51 category-dept rows
    5. Profitability Analysis — Order status realization, discount bands, negative profit, payment types
    6. Customer Segmentation  — Consumer/Corporate/Home Office, repeat cohorts, segment x mode matrix
    7. Monthly Trends         — 37-month trend, yearly comparison (2018 flagged partial), Jan YoY
    8. Data                   — Full 180,519 order items (39 cleaned columns + 6 Pivot-helper cols)

Uses real Excel Tables, dynamic Excel formulas referencing the Data table (no double-counting),
conditional formatting, Data Validation, corporate styling, and native Excel charts.

Note: Native PivotTables, PivotCharts, and Slicers are added by the companion Excel COM
      script (scripts/enhance_excel_com.ps1) because openpyxl cannot write Pivot caches/slicers.
      Raw and cleaned datasets and Stage 1–4 outputs are NEVER modified.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd
import openpyxl
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = PROJECT_ROOT / "data" / "processed" / "supply_chain_cleaned.csv"
SQL_RESULTS = PROJECT_ROOT / "data" / "reports" / "sql_business_results"
OUTPUT_XLSX = PROJECT_ROOT / "excel" / "Supply_Chain_Analytics.xlsx"

# ---------------------------------------------------------------------------
# Corporate Theme Palette
# ---------------------------------------------------------------------------
NAVY = "1B365D"
NAVY_DARK = "10233F"
BLUE = "1D4ED8"
TEAL = "0D9488"
SLATE = "334155"
AMBER = "D97706"
RED = "DC2626"
LIGHT_BG = "F1F5F9"
CARD_BG = "FFFFFF"
SUB_BG = "E2E8F0"
WARN_BG = "FEF3C7"
WARN_TXT = "92400E"
BAD_BG = "FEE2E2"
BAD_TXT = "991B1B"
GOOD_BG = "DCFCE7"
GOOD_TXT = "166534"
BORDER_COLOR = "CBD5E1"

FONT_FAMILY = "Calibri"
THIN_SIDE = Side(style="thin", color=BORDER_COLOR)
MED_NAVY = Side(style="medium", color=NAVY)
MED_TEAL = Side(style="medium", color=TEAL)
DOUBLE_NAVY = Side(style="double", color=NAVY)
CARD_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=THIN_SIDE)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(top=THIN_SIDE, bottom=DOUBLE_NAVY, left=THIN_SIDE, right=THIN_SIDE)

FMT_CURR = "$#,##0"
FMT_CURR2 = "$#,##0.00"
FMT_INT = "#,##0"
FMT_PCT1 = "0.0%"
FMT_PCT2 = "0.00%"
FMT_DEC2 = "0.00"
FMT_DEC3 = "0.000"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def style_banner(ws, max_col: int, title: str, subtitle: str) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = Font(name=FONT_FAMILY, size=18, bold=True, color="FFFFFF")
    c1.fill = PatternFill("solid", fgColor=NAVY)
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 36

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = Font(name=FONT_FAMILY, size=9.5, italic=True, color="E2E8F0")
    c2.fill = PatternFill("solid", fgColor=SLATE)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20

    ws.views.sheetView[0].showGridLines = False


def style_section_title(ws, row: int, start_col: int, end_col: int, text: str) -> None:
    ws.merge_cells(start_row=row, start_column=start_col, end_row=row, end_column=end_col)
    c = ws.cell(row=row, column=start_col, value=text)
    c.font = Font(name=FONT_FAMILY, size=11.5, bold=True, color=NAVY)
    c.fill = PatternFill("solid", fgColor=SUB_BG)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for col in range(start_col, end_col + 1):
        ws.cell(row=row, column=col).border = Border(bottom=MED_NAVY)
    ws.row_dimensions[row].height = 22


def draw_kpi_card(
    ws,
    top_row: int,
    left_col: int,
    col_span: int,
    label: str,
    formula_or_val,
    num_fmt: str,
    accent_color: str,
    footnote: str = "",
) -> None:
    right_col = left_col + col_span - 1
    ws.merge_cells(start_row=top_row, start_column=left_col, end_row=top_row, end_column=right_col)
    ws.merge_cells(start_row=top_row + 1, start_column=left_col, end_row=top_row + 1, end_column=right_col)
    ws.merge_cells(start_row=top_row + 2, start_column=left_col, end_row=top_row + 2, end_column=right_col)

    lbl = ws.cell(row=top_row, column=left_col, value=label.upper())
    lbl.font = Font(name=FONT_FAMILY, size=8.5, bold=True, color="475569")
    lbl.alignment = Alignment(horizontal="center", vertical="bottom")

    val = ws.cell(row=top_row + 1, column=left_col, value=formula_or_val)
    val.font = Font(name=FONT_FAMILY, size=16, bold=True, color=NAVY_DARK)
    val.number_format = num_fmt
    val.alignment = Alignment(horizontal="center", vertical="center")

    sub = ws.cell(row=top_row + 2, column=left_col, value=footnote)
    sub.font = Font(name=FONT_FAMILY, size=7.5, italic=True, color="64748B")
    sub.alignment = Alignment(horizontal="center", vertical="top")

    top_side = Side(style="thick", color=accent_color)
    for r in range(top_row, top_row + 3):
        for c in range(left_col, right_col + 1):
            cell = ws.cell(row=r, column=c)
            cell.fill = PatternFill("solid", fgColor=CARD_BG)
            cell.border = Border(
                top=top_side if r == top_row else None,
                bottom=THIN_SIDE if r == top_row + 2 else None,
                left=THIN_SIDE if c == left_col else None,
                right=THIN_SIDE if c == right_col else None,
            )


def write_styled_table(
    ws,
    start_row: int,
    start_col: int,
    headers: list[str],
    rows: list[list],
    col_formats: dict[int, str] | None = None,
    table_name: str | None = None,
    total_row_values: list | None = None,
    highlight_col_idx: int | None = None,
) -> tuple[int, int]:
    """Write headers + data rows (+ optional styled Total row) and return (first_data_row, last_data_row)."""
    col_formats = col_formats or {}
    # Header
    for j, h in enumerate(headers):
        cell = ws.cell(row=start_row, column=start_col + j, value=h)
        cell.font = Font(name=FONT_FAMILY, size=9.5, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER
    ws.row_dimensions[start_row].height = 26

    first_data = start_row + 1
    for i, rdata in enumerate(rows):
        r = first_data + i
        fill_hex = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(rdata):
            c = ws.cell(row=r, column=start_col + j, value=val)
            c.font = Font(name=FONT_FAMILY, size=9.5, color="1E293B")
            c.fill = PatternFill("solid", fgColor=fill_hex)
            c.border = CELL_BORDER
            if j in col_formats:
                c.number_format = col_formats[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[r].height = 19
    last_data = first_data + len(rows) - 1

    # Add Excel Table object ONLY over header + data rows (never including manual Total row inside ref if using formulas)
    if table_name and rows:
        end_col_let = get_column_letter(start_col + len(headers) - 1)
        start_col_let = get_column_letter(start_col)
        tbl = Table(displayName=table_name, ref=f"{start_col_let}{start_row}:{end_col_let}{last_data}")
        tbl.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        ws.add_table(tbl)

    if total_row_values is not None:
        tr = last_data + 1
        for j, val in enumerate(total_row_values):
            c = ws.cell(row=tr, column=start_col + j, value=val)
            c.font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY_DARK)
            c.fill = PatternFill("solid", fgColor="E2E8F0")
            c.border = TOTAL_BORDER
            if j in col_formats:
                c.number_format = col_formats[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[tr].height = 21

    return first_data, last_data


def style_chart(chart, title: str, width_cm: float, height_cm: float, x_title: str = "", y_title: str = "") -> None:
    chart.title = title
    chart.width = width_cm
    chart.height = height_cm
    if x_title:
        chart.x_axis.title = x_title
    if y_title:
        chart.y_axis.title = y_title
    chart.y_axis.majorGridlines = openpyxl.chart.axis.ChartLines()
    if chart.legend is not None:
        chart.legend.position = "b"
    chart.style = 2


def configure_print(ws, landscape: bool = True, fit_width: int = 1, fit_height: int = 0) -> None:
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = fit_width
    ws.page_setup.fitToHeight = fit_height
    ws.page_margins.left = 0.3
    ws.page_margins.right = 0.3
    ws.page_margins.top = 0.4
    ws.page_margins.bottom = 0.4


def main() -> int:
    print("Stage 5: Building excel/Supply_Chain_Analytics.xlsx ...")
    sha_before = sha256_file(CLEAN_CSV)

    # Load cleaned data (read-only) and Stage 4 exported SQL tables
    df = pd.read_csv(CLEAN_CSV, encoding="utf-8", low_memory=False)
    df["order_dt"] = pd.to_datetime(df["order date (DateOrders)"], errors="raise")
    df["Order Year"] = df["order_dt"].dt.year
    df["Order Month"] = df["order_dt"].dt.to_period("M").astype(str)
    df["Delay Days"] = df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
    df["Is Shipped"] = (df["Delivery Status"] != "Shipping canceled").astype(int)
    df["Is First Order Line"] = (~df.duplicated(subset=["Order Id"], keep="first")).astype(int)
    df["Is Negative Profit"] = (df["Benefit per order"] < 0).astype(int)
    df_export = df.drop(columns=["order_dt"])

    n_rows = len(df_export)
    data_cols = list(df_export.columns)
    data_col_map = {col: get_column_letter(i + 1) for i, col in enumerate(data_cols)}
    last_data_row = n_rows + 1  # header at row 1

    # Convenience range helper for formulas referencing Data sheet
    def dr(col_name: str) -> str:
        L = data_col_map[col_name]
        return f"Data!${L}$2:${L}${last_data_row}"

    # Read Stage 4 verified CSVs for structured presentation tables (reconciled with formulas!)
    q_deliv_mode = pd.read_csv(SQL_RESULTS / "3_3_delivery_by_shipping_mode.csv")
    q_deliv_reg = pd.read_csv(SQL_RESULTS / "3_6_delivery_by_region.csv")
    q_mkt = pd.read_csv(SQL_RESULTS / "4_2_sales_profit_by_market.csv")
    q_reg = pd.read_csv(SQL_RESULTS / "4_3_sales_profit_by_region.csv")
    q_cat = pd.read_csv(SQL_RESULTS / "4_4_sales_profit_by_category.csv")
    q_top10_s = pd.read_csv(SQL_RESULTS / "4_5_top10_products_by_sales.csv")
    q_top10_p = pd.read_csv(SQL_RESULTS / "4_6_top10_products_by_profit.csv")
    q_neg_p = pd.read_csv(SQL_RESULTS / "4_7_negative_profit_products.csv")
    q_disc = pd.read_csv(SQL_RESULTS / "4_8_discount_vs_profitability.csv")
    q_seg = pd.read_csv(SQL_RESULTS / "5_1_customer_segment_summary.csv")
    q_seg_mode = pd.read_csv(SQL_RESULTS / "5_2_segment_by_shipping_mode.csv")
    q_monthly = pd.read_csv(SQL_RESULTS / "6_1_monthly_sales_profit_orders.csv")
    q_yearly = pd.read_csv(SQL_RESULTS / "6_2_yearly_summary_with_partial_flag.csv")
    q_jan = pd.read_csv(SQL_RESULTS / "6_4_january_yoy_apples_to_apples.csv")
    q_cohort = pd.read_csv(SQL_RESULTS / "7_5_repeat_customer_cohort_analysis.csv")
    q_real = pd.read_csv(SQL_RESULTS / "8_1_order_status_revenue_realization.csv")
    q_fraud = pd.read_csv(SQL_RESULTS / "8_6_suspected_fraud_by_payment_type.csv")

    # Bottom 10 products by sales computed cleanly from df (matches Stage 3 product_analysis.csv)
    q_bot10_s = (
        df.groupby(["Product Card Id", "Product Name", "Category Name"], as_index=False)
        .agg(
            total_quantity=("Order Item Quantity", "sum"),
            order_items=("Order Item Id", "count"),
            gross_sales=("Sales", "sum"),
            net_sales=("Order Item Total", "sum"),
            total_profit=("Benefit per order", "sum"),
        )
        .sort_values("gross_sales", ascending=True)
        .head(10)
    )
    q_bot10_s["net_margin"] = q_bot10_s["total_profit"] / q_bot10_s["net_sales"]

    wb = openpyxl.Workbook()
    # Create the 8 exact worksheets in requested order
    ws_exec = wb.active
    ws_exec.title = "Executive Summary"
    ws_deliv = wb.create_sheet("Delivery Analysis")
    ws_reg = wb.create_sheet("Regional Analysis")
    ws_prod = wb.create_sheet("Product Analysis")
    ws_prof = wb.create_sheet("Profitability Analysis")
    ws_seg = wb.create_sheet("Customer Segmentation")
    ws_month = wb.create_sheet("Monthly Trends")
    ws_data = wb.create_sheet("Data")

    # Subtle tab colors for navigation
    tab_colors = [NAVY, BLUE, TEAL, "6D28D9", AMBER, "0F766E", "475569", "94A3B8"]
    for ws, col in zip(wb.worksheets, tab_colors):
        ws.sheet_properties.tabColor = col

    # =========================================================================
    # SHEET 2: DELIVERY ANALYSIS
    # =========================================================================
    style_banner(
        ws_deliv,
        11,
        "DELIVERY PERFORMANCE & SHIPPING MODE ANALYSIS",
        "All 180,519 order items (65,752 unique orders) | Shipped denominator excludes 7,754 canceled/suspected-fraud items",
    )
    style_section_title(ws_deliv, 4, 1, 6, "1. Overall Delivery Status Distribution (Live Formulas from Data Sheet)")
    status_list = ["Late delivery", "Advance shipping", "Shipping on time", "Shipping canceled"]
    s_rows = []
    for i, st in enumerate(status_list):
        r = 6 + i
        s_rows.append([
            st,
            f'=COUNTIF({dr("Delivery Status")}, A{r})',
            f"=B{r}/$B$10",
            f'=IF(A{r}="Shipping canceled", 0, B{r}/($B$10-$B$9))',
            f'=AVERAGEIF({dr("Delivery Status")}, A{r}, {dr("Days for shipping (real)")})',
            f'=AVERAGEIF({dr("Delivery Status")}, A{r}, {dr("Days for shipment (scheduled)")})',
        ])
    write_styled_table(
        ws_deliv,
        5,
        1,
        ["Delivery Status", "Order Items", "% of All Items", "% of Shipped", "Avg Actual Days", "Avg Scheduled Days"],
        s_rows,
        col_formats={1: FMT_INT, 2: FMT_PCT2, 3: FMT_PCT2, 4: FMT_DEC2, 5: FMT_DEC2},
        table_name="tbl_DeliveryStatus",
        total_row_values=[
            "Total / Overall",
            "=SUM(B6:B9)",
            "=SUM(C6:C9)",
            "=SUM(D6:D9)",
            f'=AVERAGE({dr("Days for shipping (real)")})',
            f'=AVERAGE({dr("Days for shipment (scheduled)")})',
        ],
    )

    style_section_title(ws_deliv, 12, 1, 10, "2. Shipping Mode Performance Comparison (Live Formulas from Data Sheet)")
    modes_order = ["First Class", "Second Class", "Same Day", "Standard Class"]
    m_rows = []
    for i, md in enumerate(modes_order):
        r = 14 + i
        m_rows.append([
            md,
            f'=COUNTIF({dr("Shipping Mode")}, A{r})',
            f"=B{r}/$B$18",
            f'=COUNTIFS({dr("Shipping Mode")}, A{r}, {dr("Is Shipped")}, 1)',
            f'=COUNTIFS({dr("Shipping Mode")}, A{r}, {dr("Delivery Status")}, "Late delivery")',
            f"=E{r}/B{r}",
            f"=E{r}/D{r}",
            f'=AVERAGEIFS({dr("Days for shipment (scheduled)")}, {dr("Shipping Mode")}, A{r})',
            f'=AVERAGEIFS({dr("Days for shipping (real)")}, {dr("Shipping Mode")}, A{r}, {dr("Is Shipped")}, 1)',
            f"=I{r}-H{r}",
        ])
    write_styled_table(
        ws_deliv,
        13,
        1,
        [
            "Shipping Mode",
            "Order Items",
            "Volume Share",
            "Shipped Items",
            "Late Items",
            "Late % (All)",
            "Late % (Shipped)",
            "Scheduled Days",
            "Actual Days (Shipped)",
            "Avg Delay (Days)",
        ],
        m_rows,
        col_formats={
            1: FMT_INT, 2: FMT_PCT1, 3: FMT_INT, 4: FMT_INT,
            5: FMT_PCT2, 6: FMT_PCT2, 7: FMT_DEC2, 8: FMT_DEC3, 9: FMT_DEC3,
        },
        table_name="tbl_ShippingModes",
        total_row_values=[
            "Total / Overall",
            "=SUM(B14:B17)",
            "=SUM(C14:C17)",
            "=SUM(D14:D17)",
            "=SUM(E14:E17)",
            "=E18/B18",
            "=E18/D18",
            f'=AVERAGE({dr("Days for shipment (scheduled)")})',
            f'=AVERAGEIFS({dr("Days for shipping (real)")}, {dr("Is Shipped")}, 1)',
            "=I18-H18",
        ],
    )
    ws_deliv.conditional_formatting.add(
        "G14:G17",
        ColorScaleRule(start_type="num", start_value=0.35, start_color="DCFCE7", mid_type="num", mid_value=0.65, mid_color="FEF3C7", end_type="num", end_value=1.0, end_color="FEE2E2"),
    )

    # Region delivery table
    style_section_title(ws_deliv, 20, 1, 8, "3. Late Delivery Performance by Region (All 23 Order Regions)")
    rd_rows = []
    for _, row in q_deliv_reg.iterrows():
        rd_rows.append([
            row["order_region"], row["market"], int(row["total_items"]), int(row["shipped_items"]),
            int(row["late_items"]), float(row["late_pct_shipped"]) / 100.0,
            float(row["avg_actual_days"]), float(row["avg_scheduled_days"]),
        ])
    dreg_s, dreg_e = write_styled_table(
        ws_deliv,
        21,
        1,
        ["Order Region", "Market", "Total Items", "Shipped Items", "Late Items", "Late % (Shipped)", "Avg Actual Days", "Avg Scheduled Days"],
        rd_rows,
        col_formats={2: FMT_INT, 3: FMT_INT, 4: FMT_INT, 5: FMT_PCT2, 6: FMT_DEC3, 7: FMT_DEC3},
        table_name="tbl_DeliveryRegions",
    )
    ws_deliv.conditional_formatting.add(
        f"F{dreg_s}:F{dreg_e}",
        ColorScaleRule(start_type="min", start_color="DCFCE7", mid_type="percentile", mid_value=50, mid_color="FEF3C7", end_type="max", end_color="FEE2E2"),
    )

    # Monthly delivery performance table
    style_section_title(ws_deliv, 46, 1, 7, "4. Monthly Delivery Performance Trend (2018-01 = Partial Year)")
    md_rows = []
    for _, row in q_monthly.iterrows():
        md_rows.append([
            row["year_month"], int(row["order_items"]), int(row["unique_orders"]),
            float(row["late_pct_shipped"]) / 100.0, row["period_flag"],
        ])
    dm_s, dm_e = write_styled_table(
        ws_deliv,
        47,
        1,
        ["Year-Month", "Order Items", "Unique Orders", "Late % (Shipped)", "Period Note"],
        md_rows,
        col_formats={1: FMT_INT, 2: FMT_INT, 3: FMT_PCT2},
        table_name="tbl_DeliveryMonthly",
    )

    # Delivery Charts (placed cleanly to the right of tables)
    ch_d1 = BarChart()
    ch_d1.type = "bar"
    ch_d1.add_data(Reference(ws_deliv, min_col=2, min_row=5, max_row=9), titles_from_data=True)
    ch_d1.set_categories(Reference(ws_deliv, min_col=1, min_row=6, max_row=9))
    ch_d1.series[0].graphicalProperties.solidFill = NAVY
    style_chart(ch_d1, "Delivery Status Distribution (Order Items)", 14, 7.2)
    ch_d1.legend = None
    ws_deliv.add_chart(ch_d1, "H4")

    ch_d2 = BarChart()
    ch_d2.type = "col"
    ch_d2.grouping = "clustered"
    ch_d2.add_data(Reference(ws_deliv, min_col=8, max_col=9, min_row=13, max_row=17), titles_from_data=True)
    ch_d2.set_categories(Reference(ws_deliv, min_col=1, min_row=14, max_row=17))
    ch_d2.series[0].graphicalProperties.solidFill = BLUE
    ch_d2.series[1].graphicalProperties.solidFill = RED
    style_chart(ch_d2, "Scheduled vs. Actual Shipping Days by Mode", 15, 8.0, y_title="Days")
    ws_deliv.add_chart(ch_d2, "J20")

    ch_d3 = BarChart()
    ch_d3.type = "col"
    ch_d3.add_data(Reference(ws_deliv, min_col=7, min_row=13, max_row=17), titles_from_data=True)
    ch_d3.set_categories(Reference(ws_deliv, min_col=1, min_row=14, max_row=17))
    ch_d3.series[0].graphicalProperties.solidFill = AMBER
    ch_d3.y_axis.numFmt = "0%"
    ch_d3.y_axis.scaling.min = 0
    ch_d3.y_axis.scaling.max = 1.05
    ch_d3.legend = None
    style_chart(ch_d3, "Late Delivery % (Shipped) by Mode", 15, 7.8)
    ws_deliv.add_chart(ch_d3, "J36")

    ch_d4 = LineChart()
    ch_d4.add_data(Reference(ws_deliv, min_col=4, min_row=47, max_row=dm_e), titles_from_data=True)
    ch_d4.set_categories(Reference(ws_deliv, min_col=1, min_row=48, max_row=dm_e))
    ch_d4.series[0].graphicalProperties.line.solidFill = RED
    ch_d4.series[0].graphicalProperties.line.width = 25000
    ch_d4.y_axis.numFmt = "0%"
    ch_d4.y_axis.scaling.min = 0.50
    ch_d4.y_axis.scaling.max = 0.62
    ch_d4.legend = None
    style_chart(ch_d4, "Monthly Late Delivery % (Shipped, Jan 2015–Jan 2018)", 17.5, 8.8)
    ws_deliv.add_chart(ch_d4, "G46")

    for col, w in {1: 21, 2: 14, 3: 13, 4: 13, 5: 13, 6: 15, 7: 16, 8: 15, 9: 17, 10: 15, 11: 12}.items():
        ws_deliv.column_dimensions[get_column_letter(col)].width = w
    configure_print(ws_deliv)

    # =========================================================================
    # SHEET 3: REGIONAL ANALYSIS
    # =========================================================================
    style_banner(
        ws_reg,
        10,
        "REGIONAL & MARKET PERFORMANCE ANALYSIS",
        "Gross sales, net sales, profitability, and late delivery % across 5 Markets & 23 Order Regions | Note: Rolling Market coverage by month",
    )
    style_section_title(ws_reg, 4, 1, 9, "1. Performance by Market (Live Formulas from Data Sheet)")
    mk_order = ["Europe", "LATAM", "Pacific Asia", "USCA", "Africa"]
    mk_rows = []
    for i, mk in enumerate(mk_order):
        r = 6 + i
        mk_rows.append([
            mk,
            f'=COUNTIF({dr("Market")}, A{r})',
            f'=SUMIFS({dr("Is First Order Line")}, {dr("Market")}, A{r})',
            f'=SUMIFS({dr("Sales")}, {dr("Market")}, A{r})',
            f"=D{r}/$D$11",
            f'=SUMIFS({dr("Order Item Total")}, {dr("Market")}, A{r})',
            f'=SUMIFS({dr("Benefit per order")}, {dr("Market")}, A{r})',
            f"=G{r}/F{r}",
            f'=COUNTIFS({dr("Market")}, A{r}, {dr("Delivery Status")}, "Late delivery")/COUNTIFS({dr("Market")}, A{r}, {dr("Is Shipped")}, 1)',
        ])
    write_styled_table(
        ws_reg,
        5,
        1,
        ["Market", "Order Items", "Unique Orders", "Gross Sales", "Sales Share", "Net Sales", "Total Profit", "Net Margin %", "Late % (Shipped)"],
        mk_rows,
        col_formats={1: FMT_INT, 2: FMT_INT, 3: FMT_CURR2, 4: FMT_PCT2, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2, 8: FMT_PCT2},
        table_name="tbl_Markets",
        total_row_values=[
            "Total / Overall",
            "=SUM(B6:B10)", "=SUM(C6:C10)", "=SUM(D6:D10)", "=SUM(E6:E10)", "=SUM(F6:F10)", "=SUM(G6:G10)",
            "=G11/F11",
            f'=COUNTIFS({dr("Delivery Status")}, "Late delivery")/COUNTIFS({dr("Is Shipped")}, 1)',
        ],
    )

    style_section_title(ws_reg, 13, 1, 9, "2. Performance by Order Region (All 23 Regions — Conditional Formatting on Margin & Late %)")
    reg_late_lookup = dict(zip(q_deliv_reg["order_region"], q_deliv_reg["late_pct_shipped"]))
    rg_rows = []
    for _, row in q_reg.iterrows():
        rg_rows.append([
            row["order_region"], row["market"], int(row["order_items"]), int(row["unique_orders"]),
            float(row["gross_sales"]), float(row["gross_sales_share_pct"]) / 100.0,
            float(row["total_profit"]), float(row["net_profit_margin_pct"]) / 100.0,
            float(reg_late_lookup[row["order_region"]]) / 100.0,
        ])
    rg_s, rg_e = write_styled_table(
        ws_reg,
        14,
        1,
        ["Order Region", "Market", "Order Items", "Unique Orders", "Gross Sales", "Sales Share", "Total Profit", "Net Margin %", "Late % (Shipped)"],
        rg_rows,
        col_formats={2: FMT_INT, 3: FMT_INT, 4: FMT_CURR2, 5: FMT_PCT2, 6: FMT_CURR2, 7: FMT_PCT2, 8: FMT_PCT2},
        table_name="tbl_Regions",
        total_row_values=[
            "Total / Overall", "All", f"=SUM(C15:C37)", f"=SUM(D15:D37)", f"=SUM(E15:E37)", f"=SUM(F15:F37)",
            f"=SUM(G15:G37)", "=G38/('Regional Analysis'!F11)",
            f'=COUNTIFS({dr("Delivery Status")}, "Late delivery")/COUNTIFS({dr("Is Shipped")}, 1)',
        ],
    )
    ws_reg.conditional_formatting.add(f"H{rg_s}:H{rg_e}", ColorScaleRule(start_type="min", start_color="FEE2E2", mid_type="percentile", mid_value=50, mid_color="FEF3C7", end_type="max", end_color="DCFCE7"))
    ws_reg.conditional_formatting.add(f"I{rg_s}:I{rg_e}", ColorScaleRule(start_type="min", start_color="DCFCE7", mid_type="percentile", mid_value=50, mid_color="FEF3C7", end_type="max", end_color="FEE2E2"))

    # Regional Charts
    ch_r1 = BarChart()
    ch_r1.type = "col"
    ch_r1.add_data(Reference(ws_reg, min_col=4, min_row=5, max_row=10), titles_from_data=True)
    ch_r1.set_categories(Reference(ws_reg, min_col=1, min_row=6, max_row=10))
    ch_r1.series[0].graphicalProperties.solidFill = NAVY
    ch_r1.legend = None
    style_chart(ch_r1, "Gross Sales by Market (USD)", 14, 7.6)
    ws_reg.add_chart(ch_r1, "K4")

    ch_r2 = BarChart()
    ch_r2.type = "bar"
    ch_r2.add_data(Reference(ws_reg, min_col=7, min_row=14, max_row=28), titles_from_data=True)
    ch_r2.set_categories(Reference(ws_reg, min_col=1, min_row=15, max_row=28))
    ch_r2.series[0].graphicalProperties.solidFill = TEAL
    ch_r2.legend = None
    style_chart(ch_r2, "Total Profit — Top 14 Order Regions (USD)", 14, 9.2)
    ws_reg.add_chart(ch_r2, "K18")

    ch_r3 = BarChart()
    ch_r3.type = "bar"
    ch_r3.add_data(Reference(ws_reg, min_col=9, min_row=14, max_row=rg_e), titles_from_data=True)
    ch_r3.set_categories(Reference(ws_reg, min_col=1, min_row=15, max_row=rg_e))
    ch_r3.series[0].graphicalProperties.solidFill = RED
    ch_r3.y_axis.numFmt = "0%"
    ch_r3.y_axis.scaling.min = 0.48
    ch_r3.y_axis.scaling.max = 0.62
    ch_r3.legend = None
    style_chart(ch_r3, "Late Delivery % (Shipped) — All 23 Regions", 14, 11.2)
    ws_reg.add_chart(ch_r3, "K36")

    for col, w in {1: 21, 2: 14, 3: 12, 4: 13, 5: 16, 6: 12, 7: 15, 8: 13, 9: 15, 10: 4}.items():
        ws_reg.column_dimensions[get_column_letter(col)].width = w
    configure_print(ws_reg)

    # =========================================================================
    # SHEET 4: PRODUCT ANALYSIS
    # =========================================================================
    style_banner(
        ws_prod,
        9,
        "PRODUCT & CATEGORY PERFORMANCE ANALYSIS",
        "118 SKUs across 50 Category Names (51 Category–Department pairs) | Top 10 SKUs generate 89.98% of gross sales & 89.70% of profit",
    )

    style_section_title(ws_prod, 4, 1, 8, "1. Top 10 Products by Gross Sales")
    t10s_rows = [
        [int(r["product_card_id"]), r["product_name"], r["category_name"], int(r["total_quantity"]),
         float(r["gross_sales"]), float(r["gross_sales_share_pct"]) / 100.0, float(r["total_profit"]), float(r["net_profit_margin_pct"]) / 100.0]
        for _, r in q_top10_s.iterrows()
    ]
    write_styled_table(
        ws_prod, 5, 1,
        ["SKU ID", "Product Name", "Category", "Units", "Gross Sales", "Sales Share", "Total Profit", "Net Margin %"],
        t10s_rows,
        col_formats={3: FMT_INT, 4: FMT_CURR2, 5: FMT_PCT2, 6: FMT_CURR2, 7: FMT_PCT2},
        table_name="tbl_Top10Sales",
        total_row_values=["", "Top 10 Total", "", "=SUM(D6:D15)", "=SUM(E6:E15)", "=SUM(F6:F15)", "=SUM(G6:G15)", ""],
    )

    style_section_title(ws_prod, 18, 1, 8, "2. Top 10 Products by Total Profit")
    t10p_rows = [
        [int(r["product_card_id"]), r["product_name"], r["category_name"], int(r["total_quantity"]),
         float(r["gross_sales"]), float(r["total_profit"]), float(r["profit_share_pct"]) / 100.0, float(r["net_profit_margin_pct"]) / 100.0]
        for _, r in q_top10_p.iterrows()
    ]
    write_styled_table(
        ws_prod, 19, 1,
        ["SKU ID", "Product Name", "Category", "Units", "Gross Sales", "Total Profit", "Profit Share", "Net Margin %"],
        t10p_rows,
        col_formats={3: FMT_INT, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_PCT2, 7: FMT_PCT2},
        table_name="tbl_Top10Profit",
        total_row_values=["", "Top 10 Total", "", "=SUM(D20:D29)", "=SUM(E20:E29)", "=SUM(F20:F29)", "=SUM(G20:G29)", ""],
    )

    style_section_title(ws_prod, 32, 1, 8, "3. Bottom 10 Products by Gross Sales")
    b10s_rows = [
        [int(r["Product Card Id"]), r["Product Name"], r["Category Name"], int(r["total_quantity"]),
         float(r["gross_sales"]), float(r["net_sales"]), float(r["total_profit"]), float(r["net_margin"])]
        for _, r in q_bot10_s.iterrows()
    ]
    write_styled_table(
        ws_prod, 33, 1,
        ["SKU ID", "Product Name", "Category", "Units", "Gross Sales", "Net Sales", "Total Profit", "Net Margin %"],
        b10s_rows,
        col_formats={3: FMT_INT, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2},
        table_name="tbl_Bottom10Sales",
    )

    style_section_title(ws_prod, 46, 1, 9, "4. Loss-Making Products (Negative Cumulative Profit — All 3 SKUs)")
    np_rows = [
        [int(r["product_card_id"]), r["product_name"], r["category_name"], r["department_name"], int(r["order_items"]),
         float(r["gross_sales"]), float(r["total_profit"]), float(r["net_profit_margin_pct"]) / 100.0, float(r["negative_profit_item_pct"]) / 100.0]
        for _, r in q_neg_p.iterrows()
    ]
    np_s, np_e = write_styled_table(
        ws_prod, 47, 1,
        ["SKU ID", "Product Name", "Category", "Department", "Items", "Gross Sales", "Total Profit", "Net Margin %", "Loss Item %"],
        np_rows,
        col_formats={4: FMT_INT, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2, 8: FMT_PCT2},
        table_name="tbl_LossProducts",
    )
    ws_prod.conditional_formatting.add(f"G{np_s}:G{np_e}", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor=BAD_BG), font=Font(color=BAD_TXT, bold=True)))

    style_section_title(ws_prod, 52, 1, 8, "5. Category-Wise Sales & Profit (Note: 'Electronics' splits across Footwear ID 13 & Outdoors ID 37)")
    cat_rows = [
        [r["category_name"], r["department_name"], int(r["product_count"]), int(r["total_quantity"]),
         float(r["gross_sales"]), float(r["net_sales"]), float(r["total_profit"]), float(r["net_profit_margin_pct"]) / 100.0]
        for _, r in q_cat.iterrows()
    ]
    ct_s, ct_e = write_styled_table(
        ws_prod, 53, 1,
        ["Category Name", "Department", "SKUs", "Units", "Gross Sales", "Net Sales", "Total Profit", "Net Margin %"],
        cat_rows,
        col_formats={2: FMT_INT, 3: FMT_INT, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2},
        table_name="tbl_Categories",
    )

    ch_p1 = BarChart()
    ch_p1.type = "bar"
    ch_p1.add_data(Reference(ws_prod, min_col=5, min_row=5, max_row=15), titles_from_data=True)
    ch_p1.set_categories(Reference(ws_prod, min_col=2, min_row=6, max_row=15))
    ch_p1.series[0].graphicalProperties.solidFill = NAVY
    ch_p1.legend = None
    style_chart(ch_p1, "Top 10 Products by Gross Sales (USD)", 15, 8.2)
    ws_prod.add_chart(ch_p1, "K4")

    ch_p2 = BarChart()
    ch_p2.type = "bar"
    ch_p2.add_data(Reference(ws_prod, min_col=6, min_row=19, max_row=29), titles_from_data=True)
    ch_p2.set_categories(Reference(ws_prod, min_col=2, min_row=20, max_row=29))
    ch_p2.series[0].graphicalProperties.solidFill = TEAL
    ch_p2.legend = None
    style_chart(ch_p2, "Top 10 Products by Total Profit (USD)", 15, 8.2)
    ws_prod.add_chart(ch_p2, "K19")

    ch_p3 = BarChart()
    ch_p3.type = "bar"
    ch_p3.add_data(Reference(ws_prod, min_col=5, min_row=33, max_row=43), titles_from_data=True)
    ch_p3.set_categories(Reference(ws_prod, min_col=2, min_row=34, max_row=43))
    ch_p3.series[0].graphicalProperties.solidFill = AMBER
    ch_p3.legend = None
    style_chart(ch_p3, "Bottom 10 Products by Gross Sales (USD)", 15, 8.2)
    ws_prod.add_chart(ch_p3, "K34")

    ch_p4 = BarChart()
    ch_p4.type = "bar"
    ch_p4.grouping = "clustered"
    ch_p4.add_data(Reference(ws_prod, min_col=5, min_row=53, max_row=65), titles_from_data=True)
    ch_p4.add_data(Reference(ws_prod, min_col=7, min_row=53, max_row=65), titles_from_data=True)
    ch_p4.set_categories(Reference(ws_prod, min_col=1, min_row=54, max_row=65))
    ch_p4.series[0].graphicalProperties.solidFill = BLUE
    ch_p4.series[1].graphicalProperties.solidFill = TEAL
    style_chart(ch_p4, "Top 12 Categories: Gross Sales vs. Total Profit", 15, 9.5)
    ws_prod.add_chart(ch_p4, "K52")

    for col, w in {1: 11, 2: 40, 3: 20, 4: 15, 5: 15, 6: 14, 7: 15, 8: 13, 9: 12, 10: 3}.items():
        ws_prod.column_dimensions[get_column_letter(col)].width = w
    configure_print(ws_prod)

    # =========================================================================
    # SHEET 5: PROFITABILITY ANALYSIS
    # =========================================================================
    style_banner(
        ws_prof,
        10,
        "PROFITABILITY, DISCOUNT & ORDER REALIZATION ANALYSIS",
        "Gross vs. Net Sales, discount bands (association != causation), negative-profit items (18.71%), and fraud concentration on TRANSFER",
    )
    style_section_title(ws_prof, 4, 1, 8, "1. Order Status Revenue Realization (Finalized vs. Open vs. Canceled/Fraud)")
    rl_rows = [
        [r["realization_group"], r["order_status"], int(r["order_items"]), int(r["unique_orders"]),
         float(r["gross_sales"]), float(r["net_sales"]), float(r["total_profit"]), float(r["negative_profit_item_pct"]) / 100.0]
        for _, r in q_real.iterrows()
    ]
    write_styled_table(
        ws_prof, 5, 1,
        ["Realization Group", "Order Status", "Items", "Unique Orders", "Gross Sales", "Net Sales", "Total Profit", "Loss Item %"],
        rl_rows,
        col_formats={2: FMT_INT, 3: FMT_INT, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2},
        table_name="tbl_Realization",
        total_row_values=["Total Portfolio", "All Statuses", "=SUM(C6:C14)", "=SUM(D6:D14)", "=SUM(E6:E14)", "=SUM(F6:F14)", "=SUM(G6:G14)", f'=AVERAGE({dr("Is Negative Profit")})'],
    )

    style_section_title(ws_prof, 18, 1, 9, "2. Profit & Margin by Discount Band (0.06 Rate Note: Implied Upstream Rate ~5.5% Rounded)")
    dc_rows = [
        [r["discount_band"], int(r["order_items"]), float(r["gross_sales"]), float(r["total_discount"]),
         float(r["net_sales"]), float(r["total_profit"]), float(r["gross_profit_margin_pct"]) / 100.0,
         float(r["net_profit_margin_pct"]) / 100.0, float(r["negative_profit_item_pct"]) / 100.0]
        for _, r in q_disc.iterrows()
    ]
    write_styled_table(
        ws_prof, 19, 1,
        ["Discount Band", "Items", "Gross Sales", "Total Discount", "Net Sales", "Total Profit", "Gross Margin %", "Net Margin %", "Loss Item %"],
        dc_rows,
        col_formats={1: FMT_INT, 2: FMT_CURR2, 3: FMT_CURR2, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_PCT2, 7: FMT_PCT2, 8: FMT_PCT2},
        table_name="tbl_DiscountBands",
        total_row_values=[
            "Total / Overall", "=SUM(B20:B25)", "=SUM(C20:C25)", "=SUM(D20:D25)", "=SUM(E20:E25)", "=SUM(F20:F25)",
            "=F26/C26", "=F26/E26", f'=AVERAGE({dr("Is Negative Profit")})',
        ],
    )

    style_section_title(ws_prof, 29, 1, 8, "3. Payment Type Fraud & Cancellation Audit (100% Occur on TRANSFER)")
    fr_rows = [
        [r["payment_type"], int(r["total_items"]), int(r["unique_orders"]), int(r["suspected_fraud_items"]),
         float(r["suspected_fraud_pct"]) / 100.0, int(r["canceled_items"]), float(r["canceled_pct"]) / 100.0, float(r["gross_sales"])]
        for _, r in q_fraud.iterrows()
    ]
    fr_s, fr_e = write_styled_table(
        ws_prof, 30, 1,
        ["Payment Type", "Items", "Unique Orders", "Suspected Fraud", "Fraud %", "Canceled Items", "Canceled %", "Gross Sales"],
        fr_rows,
        col_formats={1: FMT_INT, 2: FMT_INT, 3: FMT_INT, 4: FMT_PCT2, 5: FMT_INT, 6: FMT_PCT2, 7: FMT_CURR2},
        table_name="tbl_PaymentFraud",
        total_row_values=["Total", "=SUM(B31:B34)", "=SUM(C31:C34)", "=SUM(D31:D34)", "=D35/B35", "=SUM(F31:F34)", "=F35/B35", "=SUM(H31:H34)"],
    )
    ws_prof.conditional_formatting.add(f"E{fr_s}:E{fr_e}", CellIsRule(operator="greaterThan", formula=["0.01"], fill=PatternFill("solid", fgColor=BAD_BG), font=Font(color=BAD_TXT, bold=True)))

    ch_pf1 = BarChart()
    ch_pf1.type = "col"
    ch_pf1.grouping = "clustered"
    ch_pf1.add_data(Reference(ws_prof, min_col=5, max_col=7, min_row=5, max_row=14), titles_from_data=True)
    ch_pf1.set_categories(Reference(ws_prof, min_col=2, min_row=6, max_row=14))
    ch_pf1.series[0].graphicalProperties.solidFill = NAVY
    ch_pf1.series[1].graphicalProperties.solidFill = BLUE
    ch_pf1.series[2].graphicalProperties.solidFill = TEAL
    style_chart(ch_pf1, "Gross Sales, Net Sales & Profit by Order Status", 15, 8.2)
    ws_prof.add_chart(ch_pf1, "K4")

    ch_pf2 = BarChart()
    ch_pf2.type = "col"
    ch_pf2.grouping = "clustered"
    ch_pf2.add_data(Reference(ws_prof, min_col=7, max_col=8, min_row=19, max_row=25), titles_from_data=True)
    ch_pf2.set_categories(Reference(ws_prof, min_col=1, min_row=20, max_row=25))
    ch_pf2.series[0].graphicalProperties.solidFill = AMBER
    ch_pf2.series[1].graphicalProperties.solidFill = TEAL
    ch_pf2.y_axis.numFmt = "0%"
    ch_pf2.y_axis.scaling.min = 0.06
    ch_pf2.y_axis.scaling.max = 0.15
    style_chart(ch_pf2, "Gross vs. Net Profit Margin by Discount Band", 15, 8.2)
    ws_prof.add_chart(ch_pf2, "K20")

    for col, w in {1: 30, 2: 18, 3: 14, 4: 14, 5: 14, 6: 14, 7: 14, 8: 14, 9: 12, 10: 3}.items():
        ws_prof.column_dimensions[get_column_letter(col)].width = w
    configure_print(ws_prof)

    # =========================================================================
    # SHEET 6: CUSTOMER SEGMENTATION
    # =========================================================================
    style_banner(
        ws_seg,
        10,
        "CUSTOMER SEGMENTATION & REPEAT COHORT ANALYSIS",
        "True order-level AOV (Gross/Net Sales ÷ Unique Orders) | Repeat customers (4+ orders) generate 78.25% of gross sales",
    )
    style_section_title(ws_seg, 4, 1, 9, "1. Customer Segment Summary (Live Formulas from Data Sheet)")
    segs = ["Consumer", "Corporate", "Home Office"]
    sg_rows = []
    for i, sg in enumerate(segs):
        r = 6 + i
        sg_rows.append([
            sg,
            f'=COUNTIF({dr("Customer Segment")}, A{r})',
            f'=SUMIFS({dr("Is First Order Line")}, {dr("Customer Segment")}, A{r})',
            f'=SUMIFS({dr("Sales")}, {dr("Customer Segment")}, A{r})',
            f"=D{r}/$D$9",
            f'=SUMIFS({dr("Benefit per order")}, {dr("Customer Segment")}, A{r})',
            f'=F{r}/SUMIFS({dr("Order Item Total")}, {dr("Customer Segment")}, A{r})',
            f"=D{r}/C{r}",
            f'=COUNTIFS({dr("Customer Segment")}, A{r}, {dr("Delivery Status")}, "Late delivery")/COUNTIFS({dr("Customer Segment")}, A{r}, {dr("Is Shipped")}, 1)',
        ])
    write_styled_table(
        ws_seg, 5, 1,
        ["Customer Segment", "Order Items", "Unique Orders", "Gross Sales", "Sales Share", "Total Profit", "Net Margin %", "AOV (Gross)", "Late % (Shipped)"],
        sg_rows,
        col_formats={1: FMT_INT, 2: FMT_INT, 3: FMT_CURR2, 4: FMT_PCT2, 5: FMT_CURR2, 6: FMT_PCT2, 7: FMT_CURR2, 8: FMT_PCT2},
        table_name="tbl_Segments",
        total_row_values=[
            "Total / Overall", "=SUM(B6:B8)", "=SUM(C6:C8)", "=SUM(D6:D8)", "=SUM(E6:E8)", "=SUM(F6:F8)",
            f'=F9/SUM({dr("Order Item Total")})', "=D9/C9",
            f'=COUNTIFS({dr("Delivery Status")}, "Late delivery")/COUNTIFS({dr("Is Shipped")}, 1)',
        ],
    )

    style_section_title(ws_seg, 12, 1, 8, "2. Customer Frequency Cohorts (Order-Level Repeat Behavior)")
    ch_rows = [
        [r["frequency_tier"], int(r["customer_count"]), float(r["customer_share_pct"]) / 100.0, int(r["total_orders"]),
         float(r["gross_sales"]), float(r["total_profit"]), float(r["avg_sales_per_customer"]), float(r["avg_lifespan_days"])]
        for _, r in q_cohort.iterrows()
    ]
    write_styled_table(
        ws_seg, 13, 1,
        ["Frequency Tier", "Customers", "Customer Share", "Total Orders", "Gross Sales", "Total Profit", "Avg Sales / Cust", "Avg Lifespan (Days)"],
        ch_rows,
        col_formats={1: FMT_INT, 2: FMT_PCT2, 3: FMT_INT, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_CURR2, 7: "0.0"},
        table_name="tbl_Cohorts",
        total_row_values=["Total", "=SUM(B14:B17)", "=SUM(C14:C17)", "=SUM(D14:D17)", "=SUM(E14:E17)", "=SUM(F14:F17)", "=E18/B18", ""],
    )

    style_section_title(ws_seg, 21, 1, 6, "3. Customer Segment × Shipping Mode Breakdown")
    sm_rows = [
        [r["customer_segment"], r["shipping_mode"], int(r["order_items"]), int(r["unique_orders"]),
         float(r["gross_sales"]), float(r["late_pct_shipped"]) / 100.0]
        for _, r in q_seg_mode.iterrows()
    ]
    write_styled_table(
        ws_seg, 22, 1,
        ["Customer Segment", "Shipping Mode", "Order Items", "Unique Orders", "Gross Sales", "Late % (Shipped)"],
        sm_rows,
        col_formats={2: FMT_INT, 3: FMT_INT, 4: FMT_CURR2, 5: FMT_PCT2},
        table_name="tbl_SegmentMode",
    )

    ch_s1 = BarChart()
    ch_s1.type = "col"
    ch_s1.add_data(Reference(ws_seg, min_col=4, min_row=5, max_row=8), titles_from_data=True)
    ch_s1.set_categories(Reference(ws_seg, min_col=1, min_row=6, max_row=8))
    ch_s1.series[0].graphicalProperties.solidFill = NAVY
    ch_s1.legend = None
    style_chart(ch_s1, "Gross Sales by Customer Segment (USD)", 13.5, 7.2)
    ws_seg.add_chart(ch_s1, "K4")

    ch_s2 = BarChart()
    ch_s2.type = "col"
    ch_s2.add_data(Reference(ws_seg, min_col=6, min_row=5, max_row=8), titles_from_data=True)
    ch_s2.set_categories(Reference(ws_seg, min_col=1, min_row=6, max_row=8))
    ch_s2.series[0].graphicalProperties.solidFill = TEAL
    ch_s2.legend = None
    style_chart(ch_s2, "Total Profit by Customer Segment (USD)", 13.5, 7.2)
    ws_seg.add_chart(ch_s2, "K19")

    ch_s3 = BarChart()
    ch_s3.type = "col"
    ch_s3.add_data(Reference(ws_seg, min_col=5, min_row=13, max_row=17), titles_from_data=True)
    ch_s3.set_categories(Reference(ws_seg, min_col=1, min_row=14, max_row=17))
    ch_s3.series[0].graphicalProperties.solidFill = BLUE
    ch_s3.legend = None
    style_chart(ch_s3, "Gross Sales by Repeat Frequency Cohort (USD)", 13.5, 7.2)
    ws_seg.add_chart(ch_s3, "K34")

    for col, w in {1: 27, 2: 16, 3: 14, 4: 15, 5: 14, 6: 15, 7: 15, 8: 15, 9: 15, 10: 3}.items():
        ws_seg.column_dimensions[get_column_letter(col)].width = w
    configure_print(ws_seg)

    # =========================================================================
    # SHEET 7: MONTHLY TRENDS
    # =========================================================================
    style_banner(
        ws_month,
        10,
        "MONTHLY & YEAR-OVER-YEAR TRENDS (JAN 2015 – JAN 2018)",
        "WARNING: 2018 contains January ONLY (partial year) | Oct 2017–Jan 2018 reflects a major catalog shift to lower-priced single-item departments",
    )
    style_section_title(ws_month, 4, 1, 9, "1. Yearly Summary Comparison (2015–2017 Complete 12-Month Years; 2018 Partial)")
    yr_rows = [
        [int(r["order_year"]), int(r["months_present"]), r["completeness_flag"], int(r["unique_orders"]),
         float(r["gross_sales"]), float(r["net_sales"]), float(r["total_profit"]),
         float(r["net_profit_margin_pct"]) / 100.0, float(r["late_pct_shipped"]) / 100.0]
        for _, r in q_yearly.iterrows()
    ]
    yr_s, yr_e = write_styled_table(
        ws_month, 5, 1,
        ["Year", "Months", "Completeness", "Unique Orders", "Gross Sales", "Net Sales", "Total Profit", "Net Margin %", "Late % (Shipped)"],
        yr_rows,
        col_formats={1: FMT_INT, 3: FMT_INT, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2, 8: FMT_PCT2},
        table_name="tbl_Yearly",
    )
    # Highlight partial year 2018 in amber
    for col in range(1, 10):
        ws_month.cell(row=yr_e, column=col).fill = PatternFill("solid", fgColor=WARN_BG)
        ws_month.cell(row=yr_e, column=col).font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=WARN_TXT)

    # YoY % helper rows right under Yearly
    ws_month.cell(row=11, column=1, value="YoY % (Complete Years):").font = Font(name=FONT_FAMILY, size=9, bold=True, color=NAVY)
    ws_month.cell(row=11, column=3, value="2016 vs 2015:").font = Font(name=FONT_FAMILY, size=9, bold=True)
    ws_month.cell(row=11, column=4, value="=(D7-D6)/D6").number_format = "+0.0%;-0.0%;0.0%"
    ws_month.cell(row=11, column=5, value="=(E7-E6)/E6").number_format = "+0.0%;-0.0%;0.0%"
    ws_month.cell(row=11, column=7, value="=(G7-G6)/G6").number_format = "+0.0%;-0.0%;0.0%"

    ws_month.cell(row=12, column=3, value="2017 vs 2016:").font = Font(name=FONT_FAMILY, size=9, bold=True)
    ws_month.cell(row=12, column=4, value="=(D8-D7)/D7").number_format = "+0.0%;-0.0%;0.0%"
    ws_month.cell(row=12, column=5, value="=(E8-E7)/E7").number_format = "+0.0%;-0.0%;0.0%"
    ws_month.cell(row=12, column=7, value="=(G8-G7)/G7").number_format = "+0.0%;-0.0%;0.0%"

    style_section_title(ws_month, 14, 1, 7, "2. Apples-to-Apples January Comparison (2015–2018)")
    jn_rows = [
        [r["year_month"], int(r["order_items"]), int(r["unique_orders"]), float(r["gross_sales"]),
         float(r["total_profit"]), float(r["avg_order_value_gross"]), float(r["late_pct_shipped"]) / 100.0]
        for _, r in q_jan.iterrows()
    ]
    write_styled_table(
        ws_month, 15, 1,
        ["Year-Month", "Order Items", "Unique Orders", "Gross Sales", "Total Profit", "AOV (Gross)", "Late % (Shipped)"],
        jn_rows,
        col_formats={1: FMT_INT, 2: FMT_INT, 3: FMT_CURR2, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_PCT2},
        table_name="tbl_JanYoY",
    )

    style_section_title(ws_month, 21, 1, 9, "3. Full 37-Month Time Series (Jan 2015 – Jan 2018)")
    mo_rows = [
        [r["year_month"], int(r["order_items"]), int(r["unique_orders"]), float(r["gross_sales"]),
         float(r["net_sales"]), float(r["total_profit"]), float(r["avg_order_value_gross"]),
         float(r["late_pct_shipped"]) / 100.0, r["period_flag"]]
        for _, r in q_monthly.iterrows()
    ]
    mo_s, mo_e = write_styled_table(
        ws_month, 22, 1,
        ["Year-Month", "Order Items", "Unique Orders", "Gross Sales", "Net Sales", "Total Profit", "AOV (Gross)", "Late % (Shipped)", "Period Flag"],
        mo_rows,
        col_formats={1: FMT_INT, 2: FMT_INT, 3: FMT_CURR2, 4: FMT_CURR2, 5: FMT_CURR2, 6: FMT_CURR2, 7: FMT_PCT2},
        table_name="tbl_MonthlyTrends",
    )
    # Flag Jan 2018 row explicitly
    for col in range(1, 10):
        ws_month.cell(row=mo_e, column=col).fill = PatternFill("solid", fgColor=WARN_BG)

    ch_m1 = LineChart()
    ch_m1.add_data(Reference(ws_month, min_col=4, max_col=5, min_row=22, max_row=mo_e), titles_from_data=True)
    ch_m1.set_categories(Reference(ws_month, min_col=1, min_row=23, max_row=mo_e))
    ch_m1.series[0].graphicalProperties.line.solidFill = NAVY
    ch_m1.series[1].graphicalProperties.line.solidFill = AMBER
    style_chart(ch_m1, "Monthly Gross & Net Sales (Jan 2015–Jan 2018*)", 16.5, 8.2)
    ws_month.add_chart(ch_m1, "K4")

    ch_m2 = LineChart()
    ch_m2.add_data(Reference(ws_month, min_col=6, min_row=22, max_row=mo_e), titles_from_data=True)
    ch_m2.set_categories(Reference(ws_month, min_col=1, min_row=23, max_row=mo_e))
    ch_m2.series[0].graphicalProperties.line.solidFill = TEAL
    ch_m2.legend = None
    style_chart(ch_m2, "Monthly Total Profit Trend (USD)", 16.5, 7.6)
    ws_month.add_chart(ch_m2, "K20")

    ch_m3 = LineChart()
    ch_m3.add_data(Reference(ws_month, min_col=3, min_row=22, max_row=mo_e), titles_from_data=True)
    ch_m3.set_categories(Reference(ws_month, min_col=1, min_row=23, max_row=mo_e))
    ch_m3.series[0].graphicalProperties.line.solidFill = "6D28D9"
    ch_m3.legend = None
    style_chart(ch_m3, "Monthly Unique Orders (Distinct Order Id)", 16.5, 7.6)
    ws_month.add_chart(ch_m3, "K36")

    ch_m4 = BarChart()
    ch_m4.type = "col"
    ch_m4.grouping = "clustered"
    ch_m4.add_data(Reference(ws_month, min_col=5, max_col=7, min_row=5, max_row=8), titles_from_data=True)
    ch_m4.set_categories(Reference(ws_month, min_col=1, min_row=6, max_row=8))
    ch_m4.series[0].graphicalProperties.solidFill = NAVY
    ch_m4.series[1].graphicalProperties.solidFill = BLUE
    ch_m4.series[2].graphicalProperties.solidFill = TEAL
    style_chart(ch_m4, "Complete Full-Year Comparison (2015–2017)", 16.5, 7.8)
    ws_month.add_chart(ch_m4, "K52")

    for col, w in {1: 12, 2: 11, 3: 22, 4: 14, 5: 14, 6: 14, 7: 13, 8: 15, 9: 23, 10: 3}.items():
        ws_month.column_dimensions[get_column_letter(col)].width = w
    configure_print(ws_month)

    # =========================================================================
    # SHEET 1: EXECUTIVE SUMMARY (DASHBOARD)
    # =========================================================================
    style_banner(
        ws_exec,
        16,
        "SUPPLY CHAIN ANALYTICS & OPTIMIZATION  |  EXECUTIVE SUMMARY",
        "DataCo SMART Supply Chain (Jan 2015 – Jan 2018*)  •  All KPIs formula-linked to Data (180,519 order items, 65,752 unique orders)  •  *2018 = Jan only",
    )

    # 8 KPI Cards (2 rows x 4 cards, each card spans 4 cols -> 16 cols)
    ws_exec.row_dimensions[3].height = 10
    ws_exec.row_dimensions[4].height = 18
    ws_exec.row_dimensions[5].height = 30
    ws_exec.row_dimensions[6].height = 16
    ws_exec.row_dimensions[7].height = 8
    ws_exec.row_dimensions[8].height = 18
    ws_exec.row_dimensions[9].height = 30
    ws_exec.row_dimensions[10].height = 16

    draw_kpi_card(ws_exec, 4, 1, 4, "Total Gross Sales", f'=SUM({dr("Sales")})', FMT_CURR2, NAVY, "Before discounts (all statuses)")
    draw_kpi_card(ws_exec, 4, 5, 4, "Total Net Sales", f'=SUM({dr("Order Item Total")})', FMT_CURR2, BLUE, "After $3.73M discounts")
    draw_kpi_card(ws_exec, 4, 9, 4, "Total Profit", f'=SUM({dr("Benefit per order")})', FMT_CURR2, TEAL, "Sum of Benefit per order")
    draw_kpi_card(ws_exec, 4, 13, 4, "Net Profit Margin", "=I5/E5", FMT_PCT2, TEAL, "Gross margin: 10.78%")

    draw_kpi_card(ws_exec, 8, 1, 4, "Unique Orders", f'=SUM({dr("Is First Order Line")})', FMT_INT, "6D28D9", "Distinct Order Id (avg 2.75 items)")
    draw_kpi_card(ws_exec, 8, 5, 4, "Total Order Items", f'=COUNTA({dr("Order Item Id")})', FMT_INT, SLATE, "Row-level Order Item Id count")
    draw_kpi_card(ws_exec, 8, 9, 4, "Total Units Sold", f'=SUM({dr("Order Item Quantity")})', FMT_INT, AMBER, "Sum of Order Item Quantity")
    draw_kpi_card(ws_exec, 8, 13, 4, "Late Delivery % (Shipped)", f'=COUNTIFS({dr("Delivery Status")},"Late delivery")/COUNTIFS({dr("Is Shipped")},1)', FMT_PCT2, RED, "54.83% across all 180,519 items")

    # Interactive Formula Filter Panel (Data Validation dropdowns — genuine Excel formula-driven filter!)
    ws_exec.row_dimensions[11].height = 10
    style_section_title(ws_exec, 12, 1, 16, "INTERACTIVE FILTER PANEL (Data Validation Dropdowns → Live SUMIFS / COUNTIFS Preview; Real Pivot Slicers Added via Excel COM)")
    ws_exec.cell(row=13, column=1, value="Market:").font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY)
    ws_exec.cell(row=13, column=2, value="All").fill = PatternFill("solid", fgColor=WARN_BG)
    ws_exec.cell(row=13, column=4, value="Shipping Mode:").font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY)
    ws_exec.cell(row=13, column=5, value="All").fill = PatternFill("solid", fgColor=WARN_BG)
    ws_exec.cell(row=13, column=7, value="Customer Segment:").font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY)
    ws_exec.cell(row=13, column=8, value="All").fill = PatternFill("solid", fgColor=WARN_BG)
    ws_exec.cell(row=13, column=10, value="Filtered Sales:").font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY)
    ws_exec.cell(row=13, column=11, value=f'=SUMIFS({dr("Sales")},{dr("Market")},IF(B13="All","*",B13),{dr("Shipping Mode")},IF(E13="All","*",E13),{dr("Customer Segment")},IF(H13="All","*",H13))').number_format = FMT_CURR2
    ws_exec.cell(row=13, column=13, value="Filtered Profit:").font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY)
    ws_exec.cell(row=13, column=14, value=f'=SUMIFS({dr("Benefit per order")},{dr("Market")},IF(B13="All","*",B13),{dr("Shipping Mode")},IF(E13="All","*",E13),{dr("Customer Segment")},IF(H13="All","*",H13))').number_format = FMT_CURR2
    for col in (2, 5, 8, 11, 14):
        ws_exec.cell(row=13, column=col).border = CELL_BORDER
        ws_exec.cell(row=13, column=col).font = Font(name=FONT_FAMILY, size=9.5, bold=True, color=NAVY_DARK)
    ws_exec.cell(row=14, column=10, value="Filtered Orders:").font = Font(name=FONT_FAMILY, size=9, bold=True, color=SLATE)
    ws_exec.cell(row=14, column=11, value=f'=SUMIFS({dr("Is First Order Line")},{dr("Market")},IF(B13="All","*",B13),{dr("Shipping Mode")},IF(E13="All","*",E13),{dr("Customer Segment")},IF(H13="All","*",H13))').number_format = FMT_INT
    ws_exec.cell(row=14, column=13, value="Filtered Late %:").font = Font(name=FONT_FAMILY, size=9, bold=True, color=SLATE)
    ws_exec.cell(row=14, column=14, value=f'=IFERROR(COUNTIFS({dr("Market")},IF(B13="All","*",B13),{dr("Shipping Mode")},IF(E13="All","*",E13),{dr("Customer Segment")},IF(H13="All","*",H13),{dr("Delivery Status")},"Late delivery")/COUNTIFS({dr("Market")},IF(B13="All","*",B13),{dr("Shipping Mode")},IF(E13="All","*",E13),{dr("Customer Segment")},IF(H13="All","*",H13),{dr("Is Shipped")},1),0)').number_format = FMT_PCT2

    # Add true Excel Data Validation lists
    dv_mkt = DataValidation(type="list", formula1='"All,Europe,LATAM,Pacific Asia,USCA,Africa"', allow_blank=False)
    dv_mode = DataValidation(type="list", formula1='"All,Standard Class,Second Class,First Class,Same Day"', allow_blank=False)
    dv_seg = DataValidation(type="list", formula1='"All,Consumer,Corporate,Home Office"', allow_blank=False)
    ws_exec.add_data_validation(dv_mkt)
    ws_exec.add_data_validation(dv_mode)
    ws_exec.add_data_validation(dv_seg)
    dv_mkt.add("B13")
    dv_mode.add("E13")
    dv_seg.add("H13")

    # 4 Executive Charts (clean 2x2 grid below filter panel)
    ex_c1 = BarChart()
    ex_c1.type = "col"
    ex_c1.add_data(Reference(ws_reg, min_col=4, min_row=5, max_row=10), titles_from_data=True)
    ex_c1.set_categories(Reference(ws_reg, min_col=1, min_row=6, max_row=10))
    ex_c1.series[0].graphicalProperties.solidFill = NAVY
    ex_c1.legend = None
    style_chart(ex_c1, "Gross Sales by Market (USD)", 15.8, 7.8)
    ws_exec.add_chart(ex_c1, "A16")

    ex_c2 = BarChart()
    ex_c2.type = "col"
    ex_c2.add_data(Reference(ws_deliv, min_col=7, min_row=13, max_row=17), titles_from_data=True)
    ex_c2.set_categories(Reference(ws_deliv, min_col=1, min_row=14, max_row=17))
    ex_c2.series[0].graphicalProperties.solidFill = RED
    ex_c2.y_axis.numFmt = "0%"
    ex_c2.y_axis.scaling.min = 0
    ex_c2.y_axis.scaling.max = 1.05
    ex_c2.legend = None
    style_chart(ex_c2, "Late Delivery % (Shipped) by Shipping Mode", 15.8, 7.8)
    ws_exec.add_chart(ex_c2, "I16")

    ex_c3 = LineChart()
    ex_c3.add_data(Reference(ws_month, min_col=4, min_row=22, max_row=mo_e), titles_from_data=True)
    ex_c3.set_categories(Reference(ws_month, min_col=1, min_row=23, max_row=mo_e))
    ex_c3.series[0].graphicalProperties.line.solidFill = BLUE
    ex_c3.legend = None
    style_chart(ex_c3, "Monthly Gross Sales Trend (Jan 2015–Jan 2018*)", 15.8, 7.8)
    ws_exec.add_chart(ex_c3, "A32")

    ex_c4 = BarChart()
    ex_c4.type = "col"
    ex_c4.grouping = "clustered"
    ex_c4.add_data(Reference(ws_seg, min_col=4, min_row=5, max_row=8), titles_from_data=True)
    ex_c4.add_data(Reference(ws_seg, min_col=6, min_row=5, max_row=8), titles_from_data=True)
    ex_c4.set_categories(Reference(ws_seg, min_col=1, min_row=6, max_row=8))
    ex_c4.series[0].graphicalProperties.solidFill = NAVY
    ex_c4.series[1].graphicalProperties.solidFill = TEAL
    style_chart(ex_c4, "Gross Sales vs. Total Profit by Segment", 15.8, 7.8)
    ws_exec.add_chart(ex_c4, "I32")

    # Key Insights & Limitations Strip
    style_section_title(ws_exec, 49, 1, 16, "KEY VERIFIED INSIGHTS & DATA LIMITATIONS")
    notes = [
        "1. Delivery SLA Gap: 57.29% of shipped items arrive late; First Class is 100.0% late (1-day SLA vs. 2.0 actual) and Second Class is 79.8% late (2-day SLA vs. 3.99 actual).",
        "2. Revenue & SKU Concentration: Top 3 markets (Europe, LATAM, Pacific Asia) = 79.99% of sales; Top 10 of 118 products = 89.98% of sales & 89.70% of profit.",
        "3. Profit & Fraud Risk: 18.71% of items lose money (-$3.88M); 100% of SUSPECTED_FRAUD (4,062 items) & CANCELED (3,692 items) occur on TRANSFER payments.",
        "4. Repeat Customers: Customers with 4+ orders (40.76% of customers) generate 78.25% of gross sales ($28.78M); AOV is consistent across segments ($553–$562).",
        "5. Scope Caveats: *2018 is January ONLY (partial year); Markets have rolling monthly coverage. Supplier-level and actual inventory data are NOT present in DataCo.",
    ]
    for i, text in enumerate(notes):
        r = 50 + i
        ws_exec.merge_cells(start_row=r, start_column=1, end_row=r, end_column=16)
        c = ws_exec.cell(row=r, column=1, value=text)
        c.font = Font(name=FONT_FAMILY, size=9, color="1E293B")
        c.fill = PatternFill("solid", fgColor=WARN_BG if i == 4 else LIGHT_BG)
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws_exec.row_dimensions[r].height = 18

    for col in range(1, 17):
        ws_exec.column_dimensions[get_column_letter(col)].width = 11.5
    configure_print(ws_exec, landscape=True, fit_width=1, fit_height=1)

    # =========================================================================
    # SHEET 8: DATA — Stage full 180,519 rows via fast CSV for Excel COM import
    # (Avoids 10-minute openpyxl DOM overhead for 8.1M cells; fallback writes
    #  header + notes if run without Excel COM.)
    # =========================================================================
    stage_csv = PROJECT_ROOT / "data" / "processed" / "_excel_data_import.csv"
    df_export.to_csv(stage_csv, index=False, encoding="utf-8")
    print(f"[OK] Staged {n_rows:,} rows x {len(data_cols)} columns to {stage_csv.relative_to(PROJECT_ROOT)} for Excel COM import.")

    ws_data.append(data_cols)
    for col_idx in range(1, len(data_cols) + 1):
        hc = ws_data.cell(row=1, column=col_idx)
        hc.font = Font(name=FONT_FAMILY, size=9.5, bold=True, color="FFFFFF")
        hc.fill = PatternFill("solid", fgColor=NAVY)
        hc.alignment = Alignment(horizontal="center", vertical="center")
    ws_data.freeze_panes = "A2"

    # Save workbook
    OUTPUT_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(OUTPUT_XLSX))

    sha_after = sha256_file(CLEAN_CSV)
    assert sha_before == sha_after, "CRITICAL: Cleaned CSV was modified!"

    size_mb = OUTPUT_XLSX.stat().st_size / (1024 ** 2)
    print(f"[OK] Saved {OUTPUT_XLSX.relative_to(PROJECT_ROOT)} ({size_mb:.2f} MB)")
    print(f"[OK] Worksheets ({len(wb.sheetnames)}): {wb.sheetnames}")
    print(f"[OK] Cleaned CSV SHA-256 unchanged: {sha_after}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
