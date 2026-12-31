"""
Generates the 7-page Power BI Report JSON (report.json) and registers the
corporate theme inside powerbi/Supply_Chain_Analytics.Report/ (PBIP format).

All visuals bind to exact table/column/measure names defined in the companion
TMDL semantic model (powerbi/Supply_Chain_Analytics.SemanticModel/).
"""

from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "powerbi" / "Supply_Chain_Analytics.Report"
THEME_SRC = ROOT / "powerbi" / "Supply_Chain_Theme.json"
THEME_DST = REPORT_DIR / "StaticResources" / "RegisteredResources" / "Supply_Chain_Theme.json"


def uid() -> str:
    return uuid.uuid4().hex[:20]


def col_expr(alias: str, prop: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}


def meas_expr(alias: str, prop: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}


def make_visual(
    x: float, y: float, w: float, h: float, z: int,
    visual_type: str,
    title: str,
    from_aliases: dict[str, str],
    projections: dict[str, list[dict]],
    selects: list[dict],
) -> dict:
    name = uid()
    sv = {
        "visualType": visual_type,
        "projections": projections,
        "prototypeQuery": {
            "Version": 2,
            "From": [{"Name": a, "Entity": ent, "Type": 0} for a, ent in from_aliases.items()],
            "Select": selects,
        },
        "drillFilterOtherVisuals": True,
        "vcObjects": {
            "title": [
                {
                    "properties": {
                        "show": {"expr": {"Literal": {"Value": "true"}}},
                        "text": {"expr": {"Literal": {"Value": f"'{title}'"}}},
                    }
                }
            ]
        },
    }
    config = {"name": name, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}], "singleVisual": sv}
    return {
        "x": x,
        "y": y,
        "z": z,
        "width": w,
        "height": h,
        "config": json.dumps(config, ensure_ascii=False),
        "filters": "[]",
    }


def kpi_card(x: float, y: float, w: float, h: float, z: int, label: str, measure_name: str) -> dict:
    qref = f"_Measures.{measure_name}"
    return make_visual(
        x, y, w, h, z,
        "card",
        label,
        {"m": "_Measures"},
        {"Values": [{"queryRef": qref}]},
        [{"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": qref}],
    )


def slicer_visual(x: float, y: float, w: float, h: float, z: int, label: str, entity: str, column: str) -> dict:
    qref = f"{entity}.{column}"
    return make_visual(
        x, y, w, h, z,
        "slicer",
        label,
        {"s": entity},
        {"Values": [{"queryRef": qref, "active": True}]},
        [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": column}, "Name": qref}],
    )


def bar_or_col_chart(
    x: float, y: float, w: float, h: float, z: int,
    visual_type: str, title: str,
    cat_entity: str, cat_col: str,
    measures: list[str],
) -> dict:
    from_aliases = {"d": cat_entity, "m": "_Measures"}
    cat_q = f"{cat_entity}.{cat_col}"
    projections = {
        "Category": [{"queryRef": cat_q, "active": True}],
        "Y": [{"queryRef": f"_Measures.{mn}"} for mn in measures],
    }
    selects = [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": cat_col}, "Name": cat_q}]
    for mn in measures:
        selects.append({"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": mn}, "Name": f"_Measures.{mn}"})
    return make_visual(x, y, w, h, z, visual_type, title, from_aliases, projections, selects)


def header_textbox(title: str, subtitle: str) -> dict:
    name = uid()
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": 12, "y": 8, "z": 0, "width": 1256, "height": 54}}],
        "singleVisual": {
            "visualType": "textbox",
            "drillFilterOtherVisuals": True,
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {"textRuns": [{"value": title, "textStyle": {"fontWeight": "bold", "fontFamily": "Segoe UI Semibold", "fontSize": "14pt", "color": "#FFFFFF"}}]},
                                {"textRuns": [{"value": subtitle, "textStyle": {"fontFamily": "Segoe UI", "fontSize": "9pt", "color": "#E2E8F0"}}]},
                            ]
                        }
                    }
                ]
            },
            "vcObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#1B365D'"}}}}}}}]
            },
        },
    }
    return {"x": 12, "y": 8, "z": 0, "width": 1256, "height": 54, "config": json.dumps(config, ensure_ascii=False), "filters": "[]"}


def slicer_strip(start_z: int = 10) -> list[dict]:
    return [
        slicer_visual(12, 68, 240, 62, start_z, "Market", "Dim_Region", "Market"),
        slicer_visual(262, 68, 245, 62, start_z + 1, "Order Region", "Dim_Region", "Order Region"),
        slicer_visual(517, 68, 245, 62, start_z + 2, "Shipping Mode", "Fact_OrderItems", "Shipping Mode"),
        slicer_visual(772, 68, 245, 62, start_z + 3, "Customer Segment", "Dim_Customer", "Customer Segment"),
        slicer_visual(1027, 68, 241, 62, start_z + 4, "Order Date", "Dim_Date", "Date"),
    ]


def build_section(ordinal: int, display_name: str, subtitle: str, visuals: list[dict]) -> dict:
    return {
        "name": f"ReportSection{uid()[:12]}",
        "displayName": display_name,
        "filters": "[]",
        "ordinal": ordinal,
        "visualContainers": [header_textbox(f"SUPPLY CHAIN ANALYTICS  |  {display_name.upper()}", subtitle)] + visuals,
        "config": json.dumps({}, ensure_ascii=False),
        "displayOption": 1,
        "width": 1280,
        "height": 720,
    }


def main() -> int:
    THEME_DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(THEME_SRC, THEME_DST)

    # Page 1: Executive Overview
    p1 = slicer_strip() + [
        kpi_card(12, 138, 148, 86, 20, "Gross Sales", "Gross Sales"),
        kpi_card(170, 138, 148, 86, 21, "Net Sales", "Net Sales"),
        kpi_card(328, 138, 148, 86, 22, "Total Profit", "Total Profit"),
        kpi_card(486, 138, 148, 86, 23, "Net Profit Margin", "Net Profit Margin"),
        kpi_card(644, 138, 148, 86, 24, "Unique Orders", "Unique Orders"),
        kpi_card(802, 138, 148, 86, 25, "Order Items", "Total Order Items"),
        kpi_card(960, 138, 148, 86, 26, "Total Units", "Total Units"),
        kpi_card(1118, 138, 150, 86, 27, "Late Rate (Shipped)", "Late Delivery Rate"),
        bar_or_col_chart(12, 234, 622, 230, 30, "clusteredColumnChart", "Gross Sales & Total Profit by Market", "Dim_Region", "Market", ["Gross Sales", "Total Profit"]),
        bar_or_col_chart(646, 234, 622, 230, 31, "clusteredColumnChart", "Late Delivery Rate (Shipped) by Shipping Mode", "Fact_OrderItems", "Shipping Mode", ["Late Delivery Rate"]),
        bar_or_col_chart(12, 474, 622, 234, 32, "lineChart", "Monthly Gross Sales Trend (2018 = Jan Only*)", "Dim_Date", "Year-Month", ["Gross Sales"]),
        bar_or_col_chart(646, 474, 622, 234, 33, "clusteredBarChart", "Delivery Status Breakdown (Order Items)", "Fact_OrderItems", "Delivery Status", ["Total Order Items"]),
    ]

    # Page 2: Delivery Performance
    p2 = slicer_strip() + [
        kpi_card(12, 138, 242, 82, 20, "Late Delivery Rate (Shipped)", "Late Delivery Rate"),
        kpi_card(265, 138, 242, 82, 21, "Exact On-Time Rate (Shipped)", "Exact On-Time Delivery Rate"),
        kpi_card(518, 138, 242, 82, 22, "Advance Rate (Shipped)", "Advance Delivery Rate"),
        kpi_card(771, 138, 242, 82, 23, "Avg Actual vs Scheduled", "Avg Actual Shipping Days"),
        kpi_card(1024, 138, 244, 82, 24, "Avg Shipping Delay (Days)", "Average Shipping Delay"),
        bar_or_col_chart(12, 230, 622, 234, 30, "clusteredColumnChart", "Scheduled vs. Actual Shipping Days by Mode", "Fact_OrderItems", "Shipping Mode", ["Avg Scheduled Shipping Days", "Avg Actual Shipping Days"]),
        bar_or_col_chart(646, 230, 622, 234, 31, "clusteredBarChart", "Late Delivery Rate (Shipped) by Order Region", "Dim_Region", "Order Region", ["Late Delivery Rate"]),
        bar_or_col_chart(12, 474, 622, 234, 32, "lineChart", "Monthly Late Delivery Rate Trend (Shipped)", "Dim_Date", "Year-Month", ["Late Delivery Rate"]),
        bar_or_col_chart(646, 474, 622, 234, 33, "clusteredBarChart", "Late vs. On-Time vs. Advance Items by Mode", "Fact_OrderItems", "Shipping Mode", ["Late Delivery Items", "On-Time Items", "Advance Delivery Items"]),
    ]

    # Page 3: Regional Performance
    p3 = slicer_strip() + [
        bar_or_col_chart(12, 138, 622, 278, 20, "clusteredColumnChart", "Gross Sales by Market (USD)", "Dim_Region", "Market", ["Gross Sales"]),
        bar_or_col_chart(646, 138, 622, 278, 21, "clusteredBarChart", "Gross Sales by Order Region (All 23)", "Dim_Region", "Order Region", ["Gross Sales"]),
        bar_or_col_chart(12, 426, 622, 282, 22, "clusteredBarChart", "Total Profit by Order Region (USD)", "Dim_Region", "Order Region", ["Total Profit"]),
        bar_or_col_chart(646, 426, 622, 282, 23, "clusteredBarChart", "Net Profit Margin & Late % by Order Region", "Dim_Region", "Order Region", ["Net Profit Margin", "Late Delivery Rate"]),
    ]

    # Page 4: Product Performance
    p4 = slicer_strip() + [
        bar_or_col_chart(12, 138, 622, 278, 20, "clusteredBarChart", "Products by Gross Sales (Apply Top N = 10 Filter)", "Dim_Product", "Product Name", ["Gross Sales"]),
        bar_or_col_chart(646, 138, 622, 278, 21, "clusteredBarChart", "Products by Total Profit (Apply Top N / <0 Filter)", "Dim_Product", "Product Name", ["Total Profit"]),
        bar_or_col_chart(12, 426, 622, 282, 22, "clusteredBarChart", "Category-Wise Gross Sales vs. Total Profit", "Dim_Product", "Category Name", ["Gross Sales", "Total Profit"]),
        bar_or_col_chart(646, 426, 622, 282, 23, "clusteredBarChart", "Department Units Ordered & Gross Sales", "Dim_Product", "Department Name", ["Total Units", "Gross Sales"]),
    ]

    # Page 5: Profitability Analysis
    p5 = slicer_strip() + [
        kpi_card(12, 138, 242, 82, 20, "Gross Sales", "Gross Sales"),
        kpi_card(265, 138, 242, 82, 21, "Net Sales", "Net Sales"),
        kpi_card(518, 138, 242, 82, 22, "Total Profit", "Total Profit"),
        kpi_card(771, 138, 242, 82, 23, "Net Profit Margin", "Net Profit Margin"),
        kpi_card(1024, 138, 244, 82, 24, "Loss-Making Item %", "Negative Profit Item %"),
        bar_or_col_chart(12, 230, 622, 234, 30, "clusteredColumnChart", "Gross Sales, Net Sales & Profit by Discount Band", "Fact_OrderItems", "Discount Band", ["Gross Sales", "Net Sales", "Total Profit"]),
        bar_or_col_chart(646, 230, 622, 234, 31, "clusteredColumnChart", "Net Profit Margin by Discount Band (Assoc. != Causation)", "Fact_OrderItems", "Discount Band", ["Net Profit Margin"]),
        bar_or_col_chart(12, 474, 622, 234, 32, "clusteredBarChart", "Gross Sales by Order Status (Realized vs. Open vs. Fraud)", "Fact_OrderItems", "Order Status", ["Gross Sales"]),
        bar_or_col_chart(646, 474, 622, 234, 33, "clusteredColumnChart", "Net Profit Margin by Customer Segment", "Dim_Customer", "Customer Segment", ["Net Profit Margin"]),
    ]

    # Page 6: Customer Analysis
    p6 = slicer_strip() + [
        kpi_card(12, 138, 306, 82, 20, "Unique Customers", "Unique Customers"),
        kpi_card(329, 138, 306, 82, 21, "Unique Orders", "Unique Orders"),
        kpi_card(646, 138, 306, 82, 22, "Avg Order Value (Gross)", "Average Order Value"),
        kpi_card(963, 138, 305, 82, 23, "Avg Profit per Order", "Avg Profit per Order"),
        bar_or_col_chart(12, 230, 622, 234, 30, "clusteredColumnChart", "Gross Sales & Total Profit by Segment", "Dim_Customer", "Customer Segment", ["Gross Sales", "Total Profit"]),
        bar_or_col_chart(646, 230, 622, 234, 31, "clusteredColumnChart", "Unique Orders & AOV by Segment", "Dim_Customer", "Customer Segment", ["Unique Orders", "Average Order Value"]),
        bar_or_col_chart(12, 474, 622, 234, 32, "clusteredColumnChart", "Late Delivery Rate (Shipped) by Segment", "Dim_Customer", "Customer Segment", ["Late Delivery Rate"]),
        bar_or_col_chart(646, 474, 622, 234, 33, "clusteredBarChart", "Sales by Payment Type (100% Fraud on TRANSFER)", "Fact_OrderItems", "Type", ["Gross Sales", "Non-Realized Gross Sales"]),
    ]

    # Page 7: Time-Series Analysis
    p7 = slicer_strip() + [
        kpi_card(12, 138, 306, 82, 20, "Gross Sales", "Gross Sales"),
        kpi_card(329, 138, 306, 82, 21, "Total Profit", "Total Profit"),
        kpi_card(646, 138, 306, 82, 22, "Unique Orders", "Unique Orders"),
        kpi_card(963, 138, 305, 82, 23, "YoY Gross Sales %", "YoY Gross Sales %"),
        bar_or_col_chart(12, 230, 622, 234, 30, "lineChart", "Monthly Gross & Net Sales (2018 = Jan Only*)", "Dim_Date", "Year-Month", ["Gross Sales", "Net Sales"]),
        bar_or_col_chart(646, 230, 622, 234, 31, "lineChart", "Monthly Total Profit Trend (USD)", "Dim_Date", "Year-Month", ["Total Profit"]),
        bar_or_col_chart(12, 474, 622, 234, 32, "lineChart", "Monthly Unique Orders (Distinct Order Id)", "Dim_Date", "Year-Month", ["Unique Orders"]),
        bar_or_col_chart(646, 474, 622, 234, 33, "clusteredColumnChart", "Yearly Sales & Profit (*2018 = Partial Year, Jan Only)", "Dim_Date", "Year", ["Gross Sales", "Total Profit"]),
    ]

    sections = [
        build_section(0, "Executive Overview", "DataCo SMART Supply Chain (Jan 2015 – Jan 2018*) | 180,519 order items • 65,752 unique orders • *2018 = Jan only", p1),
        build_section(1, "Delivery Performance", "Shipped denominator excludes 7,754 canceled/suspected-fraud items | First Class: 100.0% late • Second Class: 79.8% late", p2),
        build_section(2, "Regional Performance", "5 Markets & 23 Order Regions | Note: Rolling Market coverage by calendar month; no region is net-negative", p3),
        build_section(3, "Product Performance", "118 SKUs across 50 Category Names | Top 10 SKUs = 89.98% of sales; 3 SKUs negative cumulative profit", p4),
        build_section(4, "Profitability Analysis", "18.71% loss-making items (-$3.88M) | Discount association != causation | 100% fraud/canceled on TRANSFER", p5),
        build_section(5, "Customer Analysis", "Consumer / Corporate / Home Office | True order-level AOV | Repeat customers (4+ orders) = 78.25% of sales", p6),
        build_section(6, "Time-Series Analysis", "WARNING: 2018 contains January ONLY (partial year) | Oct 2017–Jan 2018 reflects catalog shift to lower-priced SKUs", p7),
    ]

    report = {
        "config": json.dumps({
            "version": "5.53",
            "themeCollection": {
                "baseTheme": {"name": "CY24SU06", "version": "5.55", "type": 2},
                "customTheme": {"name": "Supply_Chain_Theme.json", "version": "5.55", "type": 2},
            },
            "activeSectionIndex": 0,
            "defaultDrillFilterOtherVisuals": True,
            "settings": {"useNewFilterPaneExperience": True, "allowChangeFilterTypes": True},
        }, ensure_ascii=False),
        "layoutOptimization": 0,
        "resourcePackages": [
            {
                "resourcePackage": {
                    "disabled": False,
                    "items": [{"name": "Supply_Chain_Theme.json", "path": "Supply_Chain_Theme.json", "type": 201}],
                    "name": "RegisteredResources",
                    "type": 1,
                }
            }
        ],
        "sections": sections,
    }

    report_path = REPORT_DIR / "report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    total_visuals = sum(len(s["visualContainers"]) for s in sections)
    print(f"[OK] Wrote {report_path.relative_to(ROOT)} ({len(sections)} pages, {total_visuals} visual containers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
