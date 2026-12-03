"""Phase 3: embeddings and Chroma."""
import pytest

from rag import config, store
from rag.ingest import load_and_split


@pytest.fixture
def docs(sample_pdf, tmp_path, monkeypatch):
    """Sample chunks, with the store redirected away from the real ./chroma_db."""
    monkeypatch.setattr(config, "PERSIST_DIR", str(tmp_path / "chroma_db"))
    return load_and_split(sample_pdf, "sample.pdf")


def test_retrieves_page_two(docs):
    store.add_documents(docs)
    results = store.get_retriever().invoke("flight time of the Zorvex X1")
    assert 0 < len(results) <= config.TOP_K
    assert any(r.metadata["page"] == 2 for r in results)


def test_same_file_is_not_stored_twice(docs):
    assert store.add_documents(docs) == len(docs)
    assert store.add_documents(docs) == 0
    assert len(store._get_store().get()["ids"]) == len(docs)


def test_reset_empties_store(docs):
    store.add_documents(docs)
    store.reset_store()
    assert store.get_retriever().invoke("Zorvex") == []
