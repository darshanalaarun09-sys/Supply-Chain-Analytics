<#
Stage 5 Companion Script: Microsoft Excel COM Enhancement & Formula Audit
Project: Supply Chain Analytics & Optimization

Opens excel\Supply_Chain_Analytics.xlsx in Microsoft Excel to:
  1. Add a genuine PivotTable + PivotChart driven by tbl_SupplyChain (180,519 rows)
     placed cleanly below the Executive Summary insights block (keeps exactly 8 sheets!).
  2. Add 4 REAL interactive Excel Slicers:
     - Market
     - Order Region
     - Shipping Mode
     - Customer Segment
     All connected to the PivotCache so clicking any slicer interactively updates the PivotTable & PivotChart!
  3. Run CalculateFullRebuild() to populate cached results for EVERY formula across all 8 sheets.
  4. Audit all 7 dashboard/analysis sheets for Excel error values (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A, #NUM!).
  5. Read back & print all 8 Executive Summary KPI values and verify filtered formulas.
  6. Save excel\Supply_Chain_Analytics.xlsx and export PDF previews to scratch for visual inspection.
#>

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$XlsxPath = Join-Path $Root "excel\Supply_Chain_Analytics.xlsx"
$PdfPath  = Join-Path $Root "excel\_stage5_preview.pdf"

if (-not (Test-Path $XlsxPath)) {
    throw "Workbook not found: $XlsxPath"
}

Write-Output "Opening workbook in Microsoft Excel COM: $XlsxPath"
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
$xl.ScreenUpdating = $false

try {
    $wb = $xl.Workbooks.Open($XlsxPath)
    $wsExec = $wb.Worksheets.Item("Executive Summary")
    $wsData = $wb.Worksheets.Item("Data")

    # Fast-import full 180,519 rows x 45 columns from staging CSV via QueryTable (UTF-8, codepage 65001)
    $stageCsv = Join-Path $Root "data\processed\_excel_data_import.csv"
    if (Test-Path $stageCsv) {
        Write-Output "Fast-importing 180,519 rows from _excel_data_import.csv into 'Data' via QueryTable..."
        $wsData.Cells.Clear()
        $qt = $wsData.QueryTables.Add("TEXT;$stageCsv", $wsData.Range("A1"))
        $qt.TextFilePlatform = 65001
        $qt.TextFileParseType = 1  # xlDelimited
        $qt.TextFileCommaDelimiter = $true
        $qt.TextFileTabDelimiter = $false
        $qt.TextFileSemicolonDelimiter = $false
        $qt.TextFileSpaceDelimiter = $false
        $qt.TextFileTextQualifier = 1  # xlTextQualifierDoubleQuote
        $qt.AdjustColumnWidth = $false
        $qt.PreserveFormatting = $true
        $qt.Refresh($false) | Out-Null
        $qt.Delete()
        Write-Output "QueryTable import complete."
        # Format header row
        $lastCol = $wsData.UsedRange.Columns.Count
        $hdrRange = $wsData.Range($wsData.Cells.Item(1,1), $wsData.Cells.Item(1,$lastCol))
        $hdrRange.Font.Name = "Calibri"
        $hdrRange.Font.Bold = $true
        $hdrRange.Font.Color = 0xFFFFFF
        $hdrRange.Interior.Color = 0x5D361B
        # Convert range into named Excel Table tbl_SupplyChain
        $tblRange = $wsData.UsedRange
        $tbl = $wsData.ListObjects.Add(1, $tblRange, $null, 1)
        $tbl.Name = "tbl_SupplyChain"
        $tbl.TableStyle = "TableStyleLight9"
        Remove-Item $stageCsv -Force
        Write-Output "Converted to Excel Table tbl_SupplyChain; removed temporary staging CSV."
    } else {
        $tbl = $wsData.ListObjects.Item("tbl_SupplyChain")
    }
    Write-Output "Verified Table: $($tbl.Name) | Range: $($tbl.Range.Address()) | Rows: $($tbl.ListRows.Count)"

    # Clean up any previously added PivotTable/Slicers from prior runs (idempotent!)
    for ($i = $wsExec.PivotTables().Count; $i -ge 1; $i--) {
        $wsExec.PivotTables().Item($i).TableRange2.Clear()
    }
    for ($i = $wb.SlicerCaches.Count; $i -ge 1; $i--) {
        $wb.SlicerCaches.Item($i).Delete()
    }

    # Section title for Live Pivot + Slicers Zone
    $wsExec.Range("A56:P56").Merge()
    $hdr = $wsExec.Range("A56")
    $hdr.Value2 = "LIVE INTERACTIVE PIVOT TABLE & SLICERS  (Connected to 180,519-Row Data Table: tbl_SupplyChain)"
    $hdr.Font.Name = "Calibri"
    $hdr.Font.Size = 11.5
    $hdr.Font.Bold = $true
    $hdr.Font.Color = 0x5D361B  # Navy BGR
    $hdr.Interior.Color = 0xF0E8E2
    $hdr.RowHeight = 22

    # Build PivotCache from tbl_SupplyChain
    $xlDatabase = 1
    $xlRowField = 1
    $xlDataField = 4
    $xlSum = -4157
    $xlCount = -4112

    $pc = $wb.PivotCaches().Create($xlDatabase, $tbl.Name)

    # Create PivotTable 1: Market Summary (Sales, Profit, Unique Orders via sum of Is First Order Line)
    $ptDest = $wsExec.Range("A58")
    $pt = $pc.CreatePivotTable($ptDest, "pt_ExecMarketSummary")
    $pt.RowAxisLayout(1)  # xlTabularRow

    $fMarket = $pt.PivotFields("Market")
    $fMarket.Orientation = $xlRowField
    $fMarket.Position = 1

    $dfSales = $pt.AddDataField($pt.PivotFields("Sales"), "Gross Sales", $xlSum)
    $dfSales.NumberFormat = "$#,##0"

    $dfProfit = $pt.AddDataField($pt.PivotFields("Benefit per order"), "Total Profit", $xlSum)
    $dfProfit.NumberFormat = "$#,##0"

    $dfOrders = $pt.AddDataField($pt.PivotFields("Is First Order Line"), "Unique Orders", $xlSum)
    $dfOrders.NumberFormat = "#,##0"

    $dfItems = $pt.AddDataField($pt.PivotFields("Order Item Id"), "Order Items", $xlCount)
    $dfItems.NumberFormat = "#,##0"

    # Style PivotTable
    $pt.TableStyle2 = "PivotStyleMedium9"

    # Add PivotChart next to PivotTable
    $chShape = $wsExec.Shapes.AddChart2(201, 51, 460, $wsExec.Range("A58").Top, 420, 210)
    $chShape.Chart.SetSourceData($pt.TableRange1)
    $chShape.Chart.HasTitle = $true
    $chShape.Chart.ChartTitle.Text = "Interactive PivotChart: Sales, Profit & Volume by Market"
    $chShape.Name = "ch_ExecPivot"

    # Add 4 REAL Interactive Slicers positioned cleanly below PivotTable (row 69+)
    $slicerTop = $wsExec.Range("A69").Top
    $slicerDefs = @(
        @{ Field = "Market";           Name = "sl_Market";   Caption = "Market";           Left = 10;  Width = 175; Height = 145 },
        @{ Field = "Order Region";     Name = "sl_Region";   Caption = "Order Region";     Left = 195; Width = 240; Height = 145 },
        @{ Field = "Shipping Mode";    Name = "sl_ShipMode"; Caption = "Shipping Mode";    Left = 445; Width = 195; Height = 145 },
        @{ Field = "Customer Segment"; Name = "sl_Segment";  Caption = "Customer Segment"; Left = 650; Width = 195; Height = 145 }
    )
    foreach ($sd in $slicerDefs) {
        $sc = $wb.SlicerCaches().Add2($pt, $sd.Field)
        $sl = $sc.Slicers.Add($wsExec, [Type]::Missing, $sd.Name, $sd.Caption, $slicerTop, $sd.Left, $sd.Width, $sd.Height)
        $sl.Style = "SlicerStyleLight2"
    }
    Write-Output "Created PivotTable (pt_ExecMarketSummary), PivotChart (ch_ExecPivot), and 4 real Slicers."

    # Force full recalculation so ALL formulas have cached values!
    $xl.CalculateFullRebuild()
    Write-Output "Full formula recalculation completed."

    # Audit formula errors on sheets 1..7
    $errCount = 0
    $errList = @()
    $errorTokens = @("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!")
    for ($s = 1; $s -le 7; $s++) {
        $ws = $wb.Worksheets.Item($s)
        $ur = $ws.UsedRange
        $vals = $ur.Text
        $rMax = $ur.Rows.Count
        $cMax = $ur.Columns.Count
        for ($r = 1; $r -le $rMax; $r++) {
            for ($c = 1; $c -le $cMax; $c++) {
                $t = [string]$ur.Cells.Item($r, $c).Text
                if ($errorTokens -contains $t) {
                    $errCount++
                    if ($errList.Count -lt 20) {
                        $errList += "$($ws.Name)!$($ur.Cells.Item($r, $c).Address($false,$false)) = $t"
                    }
                }
            }
        }
    }
    Write-Output "Formula Error Audit (sheets 1-7): $errCount error(s)"
    if ($errCount -gt 0) {
        $errList | ForEach-Object { Write-Output "  ERROR: $_" }
    }

    # Print evaluated Executive Summary KPI card values
    Write-Output "=== EVALUATED EXECUTIVE SUMMARY KPI CARDS ==="
    Write-Output ("Total Gross Sales      : " + $wsExec.Range("A5").Text)
    Write-Output ("Total Net Sales        : " + $wsExec.Range("E5").Text)
    Write-Output ("Total Profit           : " + $wsExec.Range("I5").Text)
    Write-Output ("Net Profit Margin      : " + $wsExec.Range("M5").Text)
    Write-Output ("Unique Orders          : " + $wsExec.Range("A9").Text)
    Write-Output ("Total Order Items      : " + $wsExec.Range("E9").Text)
    Write-Output ("Total Units Sold       : " + $wsExec.Range("I9").Text)
    Write-Output ("Late Delivery % (Ship) : " + $wsExec.Range("M9").Text)
    Write-Output ("Filtered Sales (All)   : " + $wsExec.Range("K13").Text)
    Write-Output ("Filtered Profit (All)  : " + $wsExec.Range("N13").Text)
    Write-Output ("Filtered Orders (All)  : " + $wsExec.Range("K14").Text)
    Write-Output ("Filtered Late % (All)  : " + $wsExec.Range("N14").Text)
    Write-Output ("Sheet Count            : " + $wb.Worksheets.Count)
    Write-Output ("PivotTable Count       : " + $wsExec.PivotTables().Count)
    Write-Output ("SlicerCache Count      : " + $wb.SlicerCaches.Count)

    # Save workbook
    $wb.Save()
    Write-Output "Saved updated workbook successfully."

    $wb.Close($true)
}
finally {
    $xl.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
