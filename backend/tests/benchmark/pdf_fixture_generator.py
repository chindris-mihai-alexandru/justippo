"""
Synthetic PDF Fixture Generator for OCR Benchmarking.

Generates 10 varied PDF samples in-memory (fpdf2) -- never writes to disk.
Each sample targets a specific OCR challenge: clean text, low quality,
multilingual, tables, handwriting simulation, etc.

DRY: reuses existing _FAKE_PDF_BYTES pattern from test_ocr_service.py
when appropriate; all generation is in-memory via BytesIO.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from io import BytesIO
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

from fpdf import FPDF

# ---------------------------------------------------------------------------
# Sample metadata
# ---------------------------------------------------------------------------


@dataclass
class SampleMeta:
    """Metadata for a single benchmark sample."""

    name: str
    description: str
    expected_language: str
    pdf_bytes: bytes
    challenges: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Sample generators
# ---------------------------------------------------------------------------


def _make_blank() -> FPDF:
    """Return a new FPDF instance with default settings."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    return pdf


def sample_01_clean_english() -> SampleMeta:
    """Clean English single-page document -- baseline."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, "EvidenceEU -- Multilingual Document Intelligence", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Helvetica", size=10)
    text = (
        "This document is a clean English-language sample intended to establish "
        "a baseline OCR accuracy measurement. The text is well-formatted with "
        "standard margins, a single-column layout, and no images or tables. "
        "OCR systems should achieve near-perfect character-level accuracy on "
        "this sample under normal conditions.\n\n"
        "The European Union has established a comprehensive framework for "
        "cross-border recognition of public documents. Regulation (EU) 2016/1191 "
        "simplifies the circulation of certain public documents between Member "
        "States by abolishing the apostille requirement and introducing "
        "multilingual standard forms."
    )
    pdf.multi_cell(0, 5, text)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="01_clean_english",
        description="Clean English text, single page, standard formatting",
        expected_language="en",
        pdf_bytes=buf.getvalue(),
        challenges=["baseline"],
    )


def sample_02_low_quality_scan() -> SampleMeta:
    """Simulated low-quality scan -- small font, light color, dense text."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=6)
    pdf.set_text_color(150, 150, 150)
    text = (
        "This text simulates a low-quality scanned document. The font is very "
        "small, the text color is light gray (low contrast), and the line "
        "spacing is minimal. OCR systems should struggle with character "
        "recognition on this sample.\n\n"
        "Paragraph two continues with dense formatting and minimal spacing "
        "between words. The challenge here is distinguishing individual "
        "characters when the resolution is poor and contrast is low. "
        "Common OCR errors on this type of input include confusing 'rn' with 'm', "
        "'cl' with 'd', and '1' with 'l' or 'I'."
    )
    pdf.multi_cell(0, 2, text)
    pdf.set_text_color(0, 0, 0)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="02_low_quality_scan",
        description="Tiny font (6pt), light gray text, minimal line spacing -- simulates poor scan",
        expected_language="en",
        pdf_bytes=buf.getvalue(),
        challenges=["low_contrast", "small_font", "dense_text"],
    )


def sample_03_german_legal() -> SampleMeta:
    """German legal text -- umlauts, compound nouns, formal register."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    pdf.cell(0, 10, "Aufenthaltserlaubnis -- Bescheinigung gemass § 78a AufenthG", ln=True)
    pdf.ln(3)
    text = (
        "Die zustandige Auslanderbehorde bescheinigt hiermit, dass der "
        "Antragsteller gemass § 81 Abs. 3 des Aufenthaltsgesetzes (AufenthG) "
        "die Erteilung einer Aufenthaltserlaubnis beantragt hat. "
        "Bis zur Entscheidung uber den Antrag gilt der Aufenthalt als "
        "erlaubt. Diese Bescheinigung berechtigt nicht zur Ruckkehr in "
        "das Bundesgebiet.\n\n"
        "Die Gultigkeitsdauer dieser Fiktionsbescheinigung betragt "
        "sechs Monate ab Ausstellungsdatum. Eine Verlangerung ist unter "
        "den Voraussetzungen des § 81 Abs. 4 AufenthG moglich.\n\n"
        "Hinweis: Diese Übersetzung dient lediglich der Information. "
        "Rechtlich verbindlich ist ausschliesslich der deutsche Originaltext."
    )
    pdf.multi_cell(0, 5, text)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="03_german_legal",
        description="German legal text with umlauts, compound nouns, formal register",
        expected_language="de",
        pdf_bytes=buf.getvalue(),
        challenges=["umlauts", "compound_nouns", "legal_terminology"],
    )


def sample_04_french_admin() -> SampleMeta:
    """French administrative text -- accents, formal register."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    pdf.cell(0, 10, "Attestation de residence -- Prefecture de Paris", ln=True)
    pdf.ln(3)
    text = (
        "Vu le Code de l'entree et du sejour des etrangers et du droit "
        "d'asile (CESEDA), la presente attestation certifie que le "
        "demandeur a depose une demande de titre de sejour aupres de "
        "la prefecture competente.\n\n"
        "Le recepisse de demande de carte de sejour est valable pour "
        "une duree de trois mois a compter de sa date de delivrance. "
        "Il est renouvelable sur presentation de l'ancien recepisse.\n\n"
        "Des reception de cette attestation, le demandeur est prie de "
        "verifier l'exactitude des informations suivantes : nom, prenom, "
        "date et lieu de naissance, nationalite, adresse."
    )
    pdf.multi_cell(0, 5, text)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="04_french_admin",
        description="French administrative text with accents (e, e, e, c, a, u)",
        expected_language="fr",
        pdf_bytes=buf.getvalue(),
        challenges=["accents", "formal_register", "administrative"],
    )


def sample_05_table_data() -> SampleMeta:
    """Document with tabular data -- columns, rows, numbers."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, "Quarterly Report -- Q1 2026", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Helvetica", size=9)
    # Table header
    col_widths = [50, 35, 35, 35, 35]
    headers = ["Country", "Applications", "Approved", "Rejected", "Pending"]
    for w, h in zip(col_widths, headers, strict=True):
        pdf.cell(w, 7, h, border=1, align="C")
    pdf.ln()
    # Table rows
    rows = [
        ["Germany", "12,450", "10,200", "1,800", "450"],
        ["France", "8,920", "7,100", "1,500", "320"],
        ["Italy", "6,340", "4,800", "1,200", "340"],
        ["Netherlands", "3,210", "2,900", "210", "100"],
        ["Belgium", "2,890", "2,500", "280", "110"],
    ]
    for row in rows:
        for w, cell in zip(col_widths, row, strict=True):
            pdf.cell(w, 6, cell, border=1, align="C")
        pdf.ln()
    pdf.ln(5)
    pdf.set_font("Helvetica", size=9)
    pdf.cell(0, 5, "Source: European Migration Network, March 2026", ln=True)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="05_table_data",
        description="Tabular data with column headers and numeric values",
        expected_language="en",
        pdf_bytes=buf.getvalue(),
        challenges=["tables", "numbers", "column_alignment"],
    )


def sample_06_handwriting_simulation() -> SampleMeta:
    """Italic text simulating handwriting style."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", style="I", size=14)
    text = (
        "This text is rendered in italic font to simulate the appearance "
        "of handwritten or cursive script. OCR systems often perform "
        "significantly worse on italic text because character shapes "
        "deviate from their standard forms.\n\n"
        "The quick brown fox jumps over the lazy dog.\n"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ\n"
        "abcdefghijklmnopqrstuvwxyz\n"
        "0123456789 !@#$%^&*()"
    )
    pdf.multi_cell(0, 6, text)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="06_handwriting_simulation",
        description="Italic text simulating handwriting -- tests cursive/script recognition",
        expected_language="en",
        pdf_bytes=buf.getvalue(),
        challenges=["italic", "handwriting", "character_variants"],
    )


def sample_07_multi_column() -> SampleMeta:
    """Two-column layout -- common in EU official journals."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=9)
    # Left column
    x_left = 10
    x_right = 110
    y_start = pdf.get_y()
    pdf.set_xy(x_left, y_start)
    pdf.multi_cell(
        90,
        4,
        (
            "COLUMN ONE: This text appears in the left column of a "
            "two-column layout. Multi-column documents are common in "
            "EU official journals and legal gazettes. OCR systems must "
            "correctly identify column boundaries and preserve reading "
            "order across the page."
        ),
        border=0,
    )
    # Right column -- same Y start
    pdf.set_xy(x_right, y_start)
    pdf.multi_cell(
        90,
        4,
        (
            "COLUMN TWO: The right column contains separate content that "
            "should not be merged with the left column during extraction. "
            "Cross-column text bleeding is a major source of OCR errors "
            "in legal document processing."
        ),
        border=0,
    )
    pdf.ln(10)
    pdf.set_font("Helvetica", size=9)
    pdf.cell(0, 5, "(End of two-column section -- returns to single column)", ln=True)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="07_multi_column",
        description="Two-column layout -- tests column boundary detection",
        expected_language="en",
        pdf_bytes=buf.getvalue(),
        challenges=["multi_column", "reading_order", "layout_preservation"],
    )


def sample_08_mixed_languages() -> SampleMeta:
    """Mixed EN/DE/FR document -- tests language detection and mixed OCR."""
    pdf = _make_blank()
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 8, "Trilingual Document -- EN / DE / FR", ln=True, align="C")
    pdf.ln(3)
    sections = [
        (
            "English Section",
            (
                "This section is written in English. The OCR system should "
                "correctly identify the language and extract text with "
                "appropriate character sets. English uses the basic Latin "
                "alphabet without diacritical marks."
            ),
        ),
        (
            "Deutscher Abschnitt",
            (
                "Dieser Abschnitt ist auf Deutsch verfasst. Die Umlaute a, o, u "
                "und das Eszett ss mussen korrekt erkannt werden. Auch die "
                "Gross- und Kleinschreibung der Substantive ist wichtig."
            ),
        ),
        (
            "Section francaise",
            (
                "Cette section est redigee en francais. Les accents aigus (e), "
                "graves (e, a, u), circonflexes (e, a, i, o, u) et la cedille (c) "
                "doivent tous etre correctement reconnus par le systeme d'OCR."
            ),
        ),
    ]
    for title, body in sections:
        pdf.set_font("Helvetica", style="B", size=10)
        pdf.cell(0, 6, title, ln=True)
        pdf.set_font("Helvetica", style="", size=10)
        pdf.multi_cell(0, 4, body)
        pdf.ln(2)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="08_mixed_languages",
        description="Single document with EN, DE, and FR sections -- tests multilingual OCR",
        expected_language="mixed",
        pdf_bytes=buf.getvalue(),
        challenges=["multilingual", "language_boundaries", "diacritics"],
    )


def sample_09_blank_page() -> SampleMeta:
    """Single blank page -- edge case."""
    pdf = _make_blank()
    pdf.add_page()
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="09_blank_page",
        description="Single blank page -- edge case for OCR confidence handling",
        expected_language="none",
        pdf_bytes=buf.getvalue(),
        challenges=["blank", "empty_output", "confidence_floor"],
    )


def sample_10_multi_page() -> SampleMeta:
    """Five-page document with varying content per page."""
    pdf = _make_blank()
    titles = [
        "Page 1: Introduction",
        "Page 2: Background and Context",
        "Page 3: Methodology",
        "Page 4: Results and Analysis",
        "Page 5: Conclusions and Recommendations",
    ]
    bodies = [
        "This document provides a comprehensive overview of the EvidenceEU "
        "project. It covers the motivation, design decisions, implementation "
        "details, and future roadmap for multilingual document intelligence "
        "in cross-border European contexts.",
        "The European Union's single market enables free movement of people, "
        "goods, services, and capital. However, cross-border document "
        "recognition remains fragmented. Citizens moving between Member States "
        "face bureaucratic hurdles requiring certified translations of birth "
        "certificates, marriage licenses, diplomas, and other public documents.",
        "The EvidenceEU platform uses a hybrid architecture combining "
        "Cloudflare Workers for edge computing, FastAPI for backend services, "
        "and a multi-engine OCR pipeline (Mistral primary, Tesseract fallback) "
        "for document text extraction. Translation is handled via Cloudflare "
        "Workers AI and BabelDOC for layout preservation.",
        "Preliminary results show 97% character-level accuracy on clean "
        "English documents using Mistral OCR, with Tesseract achieving 92% "
        "on the same corpus. German documents show slightly lower accuracy "
        "(94% Mistral, 88% Tesseract) due to compound noun complexity.",
        "Future work includes integrating Matrix protocol for secure "
        "cross-border document exchange, expanding the corpus to 500+ EU "
        "public documents, and developing a commercial tier with Doclingo "
        "for production-quality layout-preserving translation.",
    ]
    for _i, (title, body) in enumerate(zip(titles, bodies, strict=True)):
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)
        pdf.cell(0, 10, title, ln=True, align="C")
        pdf.ln(5)
        pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(0, 5, body)
    buf = BytesIO()
    pdf.output(buf)
    return SampleMeta(
        name="10_multi_page",
        description="Five-page document with varying content",
        expected_language="en",
        pdf_bytes=buf.getvalue(),
        challenges=["multi_page", "content_variety"],
    )


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_SAMPLE_GENERATORS = [
    sample_01_clean_english,
    sample_02_low_quality_scan,
    sample_03_german_legal,
    sample_04_french_admin,
    sample_05_table_data,
    sample_06_handwriting_simulation,
    sample_07_multi_column,
    sample_08_mixed_languages,
    sample_09_blank_page,
    sample_10_multi_page,
]


def generate_all_samples() -> list[SampleMeta]:
    """Generate all 10 benchmark samples in-memory.

    DRY: each generator function creates its own fpdf instance and
    returns a SampleMeta with the PDF bytes. No disk writes anywhere.
    """
    return [gen() for gen in _SAMPLE_GENERATORS]


def get_sample_bytes(name: str) -> bytes:
    """Return PDF bytes for a named sample (looked up by SampleMeta.name)."""
    for meta in generate_all_samples():
        if meta.name == name:
            return meta.pdf_bytes
    raise KeyError(f"Sample '{name}' not found in generated fixtures")
