"""Build the sample PDF used by the tests."""
import sys
from pathlib import Path

import pytest
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SAMPLE_PDF = ROOT / "tests" / "data" / "sample.pdf"

# Numbered sentences so that any repeated text between chunks is real overlap.
FILLER = " ".join(
    f"Maintenance note {i}: inspect panel section {i} and record the reading in logbook {i}."
    for i in range(1, 19)
)
PAGES = [
    "The Zorvex X1 is a solar-powered drone made by Kelora Labs.",
    "The Zorvex X1 has a flight time of 47 minutes and costs 82,000 rupees. " + FILLER,
    "Kelora Labs was founded in Nagpur in 2019.",
]


def build_sample_pdf(path: Path) -> Path:
    """Write the 3-page sample PDF to `path`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(path), pagesize=A4)
    for text in PAGES:
        y = A4[1] - 50
        for line in simpleSplit(text, "Helvetica", 11, A4[0] - 100):
            pdf.drawString(50, y, line)
            y -= 14
        pdf.showPage()
    pdf.save()
    return path


@pytest.fixture(scope="session")
def sample_pdf() -> str:
    """Path to the freshly built sample PDF."""
    return str(build_sample_pdf(SAMPLE_PDF))
