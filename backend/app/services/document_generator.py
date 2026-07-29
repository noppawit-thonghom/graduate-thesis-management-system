"""Generates real PDF documents (orders/letters) with a QR verification code.

Pure-Python, no external service required (reportlab + qrcode + Pillow) — so
this works fully offline, unlike email/SMS delivery or e-signature which
need real third-party accounts (see docs/21_Future_Work.md).
"""
import io
import os

import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

DOCUMENTS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "instance", "documents")
)

# Helvetica has no Thai glyphs (renders as black boxes) — register a real
# Thai-capable font. NotoSansThai.ttf is bundled here (OFL-licensed, see
# fonts/OFL.txt) so PDF generation works offline with no system-font
# dependency, portable across macOS dev and the Linux Docker image alike.
_FONT_DIR = os.path.join(os.path.dirname(__file__), "fonts")
THAI_FONT_NAME = "NotoSansThai"
pdfmetrics.registerFont(
    TTFont(THAI_FONT_NAME, os.path.join(_FONT_DIR, "NotoSansThai.ttf"))
)


def _next_sequence(prefix, existing_count):
    return existing_count + 1


def build_document_no(prefix, year, sequence):
    return f"{prefix}-{year}-{sequence:05d}"


def render_order_pdf(*, title, body_lines, document_no, issued_at):
    """Returns PDF bytes for an order/letter with a QR code in the corner."""
    qr_img = qrcode.make(f"GAWMS-DOC:{document_no}")
    qr_buffer = io.BytesIO()
    qr_img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    pdf_buffer = io.BytesIO()
    c = canvas.Canvas(pdf_buffer, pagesize=A4)
    width, height = A4

    c.setFont(THAI_FONT_NAME, 14)
    c.drawCentredString(width / 2, height - 3 * cm, title)

    c.setFont(THAI_FONT_NAME, 10)
    c.drawString(2 * cm, height - 4 * cm, f"เลขที่เอกสาร: {document_no}")
    c.drawString(2 * cm, height - 4.6 * cm, f"วันที่ออกเอกสาร: {issued_at.strftime('%Y-%m-%d %H:%M')}")

    text_obj = c.beginText(2 * cm, height - 6 * cm)
    text_obj.setFont(THAI_FONT_NAME, 11)
    text_obj.setLeading(16)
    for line in body_lines:
        text_obj.textLine(line)
    c.drawText(text_obj)

    c.drawImage(
        ImageReader(qr_buffer),
        width - 4.5 * cm,
        2 * cm,
        width=3 * cm,
        height=3 * cm,
    )
    c.setFont(THAI_FONT_NAME, 7)
    c.drawCentredString(width - 3 * cm, 1.7 * cm, "สแกนเพื่อตรวจสอบเอกสาร")

    c.showPage()
    c.save()
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue(), f"GAWMS-DOC:{document_no}"


def save_pdf(document_no, pdf_bytes):
    os.makedirs(DOCUMENTS_DIR, exist_ok=True)
    file_path = os.path.join(DOCUMENTS_DIR, f"{document_no}.pdf")
    with open(file_path, "wb") as f:
        f.write(pdf_bytes)
    return file_path
