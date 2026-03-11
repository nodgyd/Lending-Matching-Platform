"""
PDF Lender Guideline Parser.

Extracts text from lender guideline PDFs so it can be used to build structured
policies (via API or a follow-up mapping step). Supports the workflow for adding
new lenders from PDFs.

Workflow to add a new lender from PDF:
1. Save or upload PDF to a path.
2. Call parse_lender_guideline_pdf(pdf_path) to get raw text (and optional structure).
3. Map extracted text to PolicyCriterion configs (manually, via templates, or LLM).
4. Create Lender + LenderPolicy via API: POST /api/v1/lenders with policy payload.
"""

from pathlib import Path
from typing import Any

try:
    import pdfplumber
except ImportError:
    pdfplumber = None  # type: ignore


def parse_lender_guideline_pdf(pdf_path: str | Path) -> dict[str, Any]:
    """
    Parse lender guideline PDF into structured output for downstream use.

    - Extracts text from each page (using pdfplumber when available).
    - Returns raw_text (full document) and pages (list of per-page text) so a
      human or tool can map content to LenderPolicyCreate (criteria/programs).
    - Does not auto-map PDF content to policy criteria; that step is manual or
      can be added (templates, LLM, or heuristics).

    Returns:
        dict with:
          - raw_text: str (all page text concatenated)
          - pages: list[dict] with "page" (1-based) and "text"
          - policy: None (reserved for future auto-mapped LenderPolicyCreate-shaped dict)

    Raises:
        FileNotFoundError: if pdf_path does not exist
        RuntimeError: if pdfplumber is not installed or PDF cannot be read
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    if pdfplumber is None:
        raise RuntimeError(
            "pdfplumber is required for PDF parsing. Install with: pip install pdfplumber"
        )

    pages_out: list[dict[str, Any]] = []
    all_text: list[str] = []

    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text is None:
                text = ""
            text = text.strip()
            pages_out.append({"page": i, "text": text})
            all_text.append(text)

    raw_text = "\n\n".join(all_text)

    return {
        "raw_text": raw_text,
        "pages": pages_out,
        "policy": None,  # Future: auto-mapped LenderPolicyCreate-shaped dict
    }
