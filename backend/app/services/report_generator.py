"""Exports tabular report data to CSV, XLSX, or PDF — all pure-Python,
no external service (matches spec section 8: "ควรส่งออกได้เป็น PDF, Excel และ CSV").
"""
import csv
import io

from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle

from app.services.document_generator import THAI_FONT_NAME  # also registers the font as a side effect


def to_csv(fieldnames, rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue().encode("utf-8-sig")  # BOM so Excel opens Thai text correctly


def to_xlsx(fieldnames, rows, sheet_title="Report"):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title[:31]
    ws.append(fieldnames)
    for row in rows:
        ws.append([row.get(f, "") for f in fieldnames])
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def to_pdf_table(title, fieldnames, rows):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), title=title)
    data = [fieldnames] + [[str(row.get(f, "")) for f in fieldnames] for row in rows]
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), THAI_FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2f6fed")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f6f8")]),
            ]
        )
    )
    doc.build([table])
    return buffer.getvalue()


CONTENT_TYPES = {
    "csv": "text/csv",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
}


def export(fmt, title, fieldnames, rows):
    if fmt == "csv":
        return to_csv(fieldnames, rows), CONTENT_TYPES["csv"]
    if fmt == "xlsx":
        return to_xlsx(fieldnames, rows, sheet_title=title), CONTENT_TYPES["xlsx"]
    if fmt == "pdf":
        return to_pdf_table(title, fieldnames, rows), CONTENT_TYPES["pdf"]
    raise ValueError(f"Unsupported format: {fmt}")
