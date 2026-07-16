"""Provider-neutral routing metadata for PDF uploads."""

from typing import Literal

from pydantic import BaseModel


class PDFProcessingProfile(BaseModel):
    """Describe the approved reference-only product route for a PDF."""

    route: Literal["pdf_reference_translation"] = "pdf_reference_translation"
    output_mode: Literal["reference"] = "reference"
    original_unchanged: Literal[True] = True
    form_filling_supported: Literal[False] = False
