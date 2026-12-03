"""Phase 2: loading and splitting."""
import pytest
from reportlab.pdfgen import canvas

from rag import config
from rag.ingest import load_and_split


def test_chunks_have_source_and_page(sample_pdf):
    chunks = load_and_split(sample_pdf, "sample.pdf")
    assert len(chunks) > 1
    assert all(c.metadata["source"] == "sample.pdf" for c in chunks)
    assert all(isinstance(c.metadata["page"], int) and c.metadata["page"] >= 1 for c in chunks)
    assert {c.metadata["page"] for c in chunks} == {1, 2, 3}


def test_long_page_chunks_overlap(sample_pdf):
    chunks = load_and_split(sample_pdf, "sample.pdf")
    first, second = [c.page_content for c in chunks if c.metadata["page"] == 2][:2]
    overlap = max(
        (n for n in range(1, len(second) + 1) if first.endswith(second[:n])), default=0
    )
    assert 50 <= overlap <= config.CHUNK_OVERLAP


def test_pdf_without_text_raises(tmp_path):
    path = tmp_path / "blank.pdf"
    pdf = canvas.Canvas(str(path))
    pdf.showPage()
    pdf.save()
    with pytest.raises(ValueError, match="No text found"):
        load_and_split(str(path), "blank.pdf")
