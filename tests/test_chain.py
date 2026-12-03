"""Phase 4: retrieval chain against the real Gemini API."""
import pytest

from rag import config, store
from rag.chain import ask
from rag.ingest import load_and_split

pytestmark = pytest.mark.skipif(not config.GOOGLE_API_KEY, reason="GOOGLE_API_KEY not set")


@pytest.fixture(autouse=True)
def indexed_sample(sample_pdf, tmp_path, monkeypatch):
    """Index the sample PDF in a temporary store."""
    monkeypatch.setattr(config, "PERSIST_DIR", str(tmp_path / "chroma_db"))
    store.add_documents(load_and_split(sample_pdf, "sample.pdf"))


def test_answers_from_page_two():
    result = ask("What is the flight time of the Zorvex X1?", [])
    assert "47" in result["answer"]
    assert {"source": "sample.pdf", "page": 2} in result["sources"]


def test_out_of_document_question_is_not_found():
    result = ask("What is the capital of Japan?", [])
    assert result["answer"] == config.NOT_FOUND
    assert result["sources"] == []


def test_follow_up_names_the_topic():
    first_question = "What is the Zorvex X1?"
    first = ask(first_question, [])
    result = ask("What about its price?", [(first_question, first["answer"])])
    assert "zorvex" in result["standalone_question"].lower()
    assert "82,000" in result["answer"]
