import pymupdf


class ResumeParseError(ValueError):
    """The uploaded file could not be turned into resume text."""


def parse_pdf(data: bytes) -> dict:
    """Extract text from a native (text-based) PDF using PyMuPDF.

    Returns {"page_count": ..., "char_count": ..., "text": ...}.
    """
    if not data.startswith(b"%PDF"):
        raise ResumeParseError("File is not a valid PDF.")

    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception:
        raise ResumeParseError("Could not open PDF; the file may be corrupted.")

    with doc:
        if doc.needs_pass:
            raise ResumeParseError("PDF is password-protected.")
        page_texts = [page.get_text("text", sort=True).strip() for page in doc]
        page_count = doc.page_count

    text = "\n\n".join(page_text for page_text in page_texts if page_text)
    if not text:
        raise ResumeParseError(
            "No extractable text found. Scanned/image-only PDFs are not supported yet."
        )

    return {
        "page_count": page_count,
        "char_count": len(text),
        "text": text,
    }
