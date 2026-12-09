import pymupdf
import pytest

from app.services.resume_parser import ResumeParseError, parse_pdf


def make_pdf(*page_texts, password=None) -> bytes:
    doc = pymupdf.open()
    for text in page_texts:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    if password:
        return doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw=password, owner_pw=password)
    return doc.tobytes()


def test_extracts_text_from_all_pages():
    result = parse_pdf(make_pdf("Hello Python", "Second page"))

    assert result["page_count"] == 2
    assert "Hello Python" in result["text"]
    assert "Second page" in result["text"]
    assert result["char_count"] == len(result["text"])


def test_rejects_non_pdf():
    with pytest.raises(ResumeParseError, match="not a valid PDF"):
        parse_pdf(b"just some text")


def test_rejects_corrupted_pdf():
    with pytest.raises(ResumeParseError):
        parse_pdf(b"%PDF-1.7 garbage")


def test_rejects_pdf_without_text():
    with pytest.raises(ResumeParseError, match="No extractable text"):
        parse_pdf(make_pdf(None))


def test_rejects_password_protected_pdf():
    with pytest.raises(ResumeParseError, match="password"):
        parse_pdf(make_pdf("secret", password="pw"))
