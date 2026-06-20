"""
excel_exporter.py
------------------
Builds a single, color-coded .xlsx workbook with one sheet per category
plus a Summary and a Legend sheet.

Color key:
  Green  -> account status: active
  Grey   -> account status: dead / inactive
  Yellow -> account status: unknown (rate-limited or unchecked)
  Red    -> flagged: this account is not following you back
            (red overrides the status color on that sheet, since it's
            the more actionable flag for that view)
"""

import os
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment

OUTPUT_DIR = "output"

COLOR_ACTIVE = "C6EFCE"   # green
COLOR_DEAD = "D9D9D9"     # grey
COLOR_UNKNOWN = "FFEB9C"  # yellow
COLOR_RED = "FFC7CE"      # red
HEADER_FILL = "4472C4"

STATUS_COLORS = {
    "active": COLOR_ACTIVE,
    "dead": COLOR_DEAD,
    "unknown": COLOR_UNKNOWN,
    "unchecked": COLOR_UNKNOWN,
}


def _style_header(ws, num_cols):
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = PatternFill(start_color=HEADER_FILL, end_color=HEADER_FILL, fill_type="solid")
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(horizontal="center")


def _write_category_sheet(ws, rows, force_red=False):
    headers = ["#", "Username", "Account Status"]
    ws.append(headers)
    _style_header(ws, len(headers))

    for i, entry in enumerate(rows, start=1):
        username = entry["username"]
        status = entry.get("status", "unchecked")
        ws.append([i, username, status.capitalize()])

        color = COLOR_RED if force_red else STATUS_COLORS.get(status, "FFFFFF")
        for col in range(1, len(headers) + 1):
            ws.cell(row=i + 1, column=col).fill = PatternFill(
                start_color=color, end_color=color, fill_type="solid"
            )

    ws.column_dimensions["A"].width = 6
    ws.column_dimensions["B"].width = 32
    ws.column_dimensions["C"].width = 18


def build_workbook(mutuals, not_following_back, you_dont_follow_back, stats):
    """Builds and returns the Workbook object without touching disk."""
    wb = Workbook()

    ws_nfb = wb.active
    ws_nfb.title = "Not Following Back"
    _write_category_sheet(ws_nfb, not_following_back, force_red=True)

    ws_mut = wb.create_sheet("Mutuals")
    _write_category_sheet(ws_mut, mutuals)

    ws_ydfb = wb.create_sheet("You Don't Follow Back")
    _write_category_sheet(ws_ydfb, you_dont_follow_back)

    ws_sum = wb.create_sheet("Summary")
    ws_sum.append(["Metric", "Value"])
    _style_header(ws_sum, 2)
    for key, value in stats.items():
        ws_sum.append([key.replace("_", " ").title(), value])
    ws_sum.column_dimensions["A"].width = 30
    ws_sum.column_dimensions["B"].width = 16

    ws_legend = wb.create_sheet("Legend")
    ws_legend.append(["Color", "Meaning"])
    _style_header(ws_legend, 2)
    legend_rows = [
        ("Green", "Active account", COLOR_ACTIVE),
        ("Grey", "Dead / deactivated / inactive account", COLOR_DEAD),
        ("Yellow", "Status unknown (rate-limited or not checked)", COLOR_UNKNOWN),
        ("Red", "Account is not following you back", COLOR_RED),
    ]
    for i, (name, meaning, color) in enumerate(legend_rows, start=2):
        ws_legend.cell(row=i, column=1, value=name).fill = PatternFill(
            start_color=color, end_color=color, fill_type="solid"
        )
        ws_legend.cell(row=i, column=2, value=meaning)
    ws_legend.column_dimensions["A"].width = 12
    ws_legend.column_dimensions["B"].width = 45

    return wb


def export_excel(filename, mutuals, not_following_back, you_dont_follow_back, stats):
    """Builds the workbook and saves it to OUTPUT_DIR (CLI usage)."""
    path = os.path.join(OUTPUT_DIR, filename)
    wb = build_workbook(mutuals, not_following_back, you_dont_follow_back, stats)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    wb.save(path)
    print(f"Saved XLSX -> {path}")