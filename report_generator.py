# report_generator.py
# ─────────────────────────────────────────────────────────────────────────────
# Step 7: Generate a downloadable PDF report using ReportLab
# ─────────────────────────────────────────────────────────────────────────────

import io
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY


# ── Colour palette ────────────────────────────────────────────────────────────
DARK_BLUE  = colors.HexColor("#1a3c5e")
MID_BLUE   = colors.HexColor("#2563eb")
LIGHT_GREY = colors.HexColor("#f3f4f6")
GREEN      = colors.HexColor("#16a34a")
RED        = colors.HexColor("#dc2626")
AMBER      = colors.HexColor("#d97706")
WHITE      = colors.white
BLACK      = colors.black


def _verdict_color(verdict: str):
    """Return a ReportLab color matching the BUY / HOLD / SELL verdict."""
    mapping = {"BUY": GREEN, "SELL": RED, "HOLD": AMBER}
    return mapping.get(verdict.upper(), MID_BLUE)


def generate_pdf_report(
    company_name    : str,
    symbol          : str,
    stock_data      : dict,
    indicators      : dict,
    analysis_text   : str,
    recommendation  : dict,
    chart_image_path: str | None = None,
) -> bytes:
    """
    Build a PDF investment report and return it as a bytes object.

    Parameters
    ----------
    company_name      : Display name of the company.
    symbol            : Stock ticker symbol.
    stock_data        : Formatted dict from stock_data.fetch_stock_info().
    indicators        : Formatted dict from stock_data.calculate_indicators().
    analysis_text     : Full AI analysis string from ai_analysis.get_ai_analysis().
    recommendation    : Dict with 'verdict' and 'reason' keys.
    chart_image_path  : Optional path to a saved chart PNG.

    Returns
    -------
    bytes — the complete PDF file ready for download.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()

    # ── Custom paragraph styles ───────────────────────────────────────────
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=DARK_BLUE,
        spaceAfter=4,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.grey,
        spaceAfter=6,
        alignment=TA_CENTER,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=DARK_BLUE,
        spaceBefore=14,
        spaceAfter=4,
        fontName="Helvetica-Bold",
        borderPad=2,
    )
    body_style = ParagraphStyle(
        "BodyText",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    )
    verdict_style = ParagraphStyle(
        "Verdict",
        parent=styles["Normal"],
        fontSize=22,
        textColor=WHITE,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )

    story = []

    # ── Cover header ─────────────────────────────────────────────────────
    story.append(Paragraph("Sequential Task Agent", subtitle_style))
    story.append(Paragraph("Investment Analyst Report", title_style))
    story.append(Paragraph(
        f"{company_name} ({symbol}) &nbsp;|&nbsp; "
        f"Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}",
        subtitle_style,
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=DARK_BLUE, spaceAfter=10))

    # ── Section 1: Company Information ───────────────────────────────────
    story.append(Paragraph("1. Company Information", section_style))
    info_rows = [
        ["Company Name", stock_data.get("Company Name", "N/A")],
        ["Symbol",       stock_data.get("Symbol", "N/A")],
        ["Sector",       stock_data.get("Sector", "N/A")],
        ["Industry",     stock_data.get("Industry", "N/A")],
    ]
    story.append(_build_table(info_rows))

    # ── Section 2: Financial Data ─────────────────────────────────────────
    story.append(Paragraph("2. Financial Data", section_style))
    fin_rows = [
        ["Metric", "Value"],
        ["Current Price",    stock_data.get("Current Price", "N/A")],
        ["Previous Close",   stock_data.get("Previous Close", "N/A")],
        ["Open Price",       stock_data.get("Open Price", "N/A")],
        ["Day High",         stock_data.get("Day High", "N/A")],
        ["Day Low",          stock_data.get("Day Low", "N/A")],
        ["Market Cap",       stock_data.get("Market Cap", "N/A")],
        ["P/E Ratio",        stock_data.get("P/E Ratio", "N/A")],
        ["EPS",              stock_data.get("EPS", "N/A")],
        ["Dividend Yield",   stock_data.get("Dividend Yield", "N/A")],
    ]
    story.append(_build_table(fin_rows, has_header=True))

    # ── Section 3: Financial Indicators ──────────────────────────────────
    story.append(Paragraph("3. Financial Indicators", section_style))
    ind_rows = [
        ["Indicator", "Value"],
        ["Percentage Change",     indicators.get("Percentage Change", "N/A")],
        ["52 Week High",          indicators.get("52 Week High", "N/A")],
        ["52 Week Low",           indicators.get("52 Week Low", "N/A")],
        ["Average Closing Price", indicators.get("Average Closing Price", "N/A")],
        ["Price Trend",           indicators.get("Price Trend", "N/A")],
    ]
    story.append(_build_table(ind_rows, has_header=True))

    # ── Section 4: Stock Chart (optional) ────────────────────────────────
    if chart_image_path:
        story.append(Paragraph("4. Stock Price Chart", section_style))
        try:
            from reportlab.platypus import Image as RLImage
            story.append(RLImage(chart_image_path, width=15 * cm, height=7 * cm))
        except Exception:
            story.append(Paragraph("(Chart image not available)", body_style))

    # ── Section 5: AI Financial Analysis ─────────────────────────────────
    story.append(Paragraph("5. AI Financial Analysis (IBM Granite)", section_style))
    # Wrap long lines so they fit in the PDF
    for line in analysis_text.splitlines():
        if line.strip():
            story.append(Paragraph(line.strip(), body_style))
        else:
            story.append(Spacer(1, 6))

    # ── Section 6: Investment Recommendation ─────────────────────────────
    story.append(Paragraph("6. Investment Recommendation", section_style))
    verdict = recommendation.get("verdict", "HOLD").upper()
    v_color = _verdict_color(verdict)

    verdict_table = Table(
        [[Paragraph(verdict, verdict_style)]],
        colWidths=[15 * cm],
        rowHeights=[2 * cm],
    )
    verdict_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), v_color),
        ("ROUNDEDCORNERS", [6]),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(verdict_table)
    story.append(Spacer(1, 8))
    reason_text = recommendation.get("reason", "")
    for line in reason_text.splitlines():
        if line.strip():
            story.append(Paragraph(line.strip(), body_style))

    # ── Footer ────────────────────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    story.append(Paragraph(
        "This report is AI-generated for educational purposes only. "
        "It does not constitute financial advice.",
        ParagraphStyle("Disclaimer", parent=styles["Normal"],
                       fontSize=8, textColor=colors.grey, alignment=TA_CENTER),
    ))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


# ── Helper: build a styled ReportLab table ───────────────────────────────────

def _build_table(rows: list, has_header: bool = False) -> Table:
    """Return a styled ReportLab Table from a list of [label, value] rows."""
    col_widths = [7 * cm, 8 * cm]
    t = Table(rows, colWidths=col_widths, hAlign="LEFT")

    base_style = [
        ("FONTNAME",    (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",    (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, LIGHT_GREY]),
        ("GRID",        (0, 0), (-1, -1), 0.3, colors.lightgrey),
        ("LEFTPADDING",  (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
    ]

    if has_header:
        base_style += [
            ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
            ("TEXTCOLOR",  (0, 0), (-1, 0), WHITE),
            ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ]
    else:
        # Bold the label column for info tables
        base_style += [
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 0), (0, -1), DARK_BLUE),
        ]

    t.setStyle(TableStyle(base_style))
    return t
