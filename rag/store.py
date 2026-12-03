"""Embeddings and the persistent Chroma vector store."""
from collections import Counter
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_huggingface import HuggingFaceEmbeddings

from rag import config


@lru_cache(maxsize=1)
def get_embeddings() -> HuggingFaceEmbeddings:
    """Load the embedding model once."""
    return HuggingFaceEmbeddings(model_name=config.EMBED_MODEL)


def _get_store() -> Chroma:
    """Open the persisted collection, creating it if needed."""
    return Chroma(
        collection_name=config.COLLECTION,
        embedding_function=get_embeddings(),
        persist_directory=config.PERSIST_DIR,
    )


def add_documents(docs: list[Document]) -> int:
    """Store chunks, skipping files already indexed; return the number added."""
    store = _get_store()
    sources = {doc.metadata["source"] for doc in docs}
    stored = {s for s in sources if store.get(where={"source": s}, limit=1)["ids"]}
    new_docs = [doc for doc in docs if doc.metadata["source"] not in stored]
    if not new_docs:
        return 0

    seen: Counter = Counter()
    ids = []
    for doc in new_docs:
        key = (doc.metadata["source"], doc.metadata["page"])
        ids.append(f"{key[0]}-p{key[1]}-c{seen[key]}")
        seen[key] += 1
    store.add_documents(new_docs, ids=ids)
    return len(new_docs)


def list_sources() -> list[str]:
    """Return the names of the indexed files, sorted."""
    metadatas = _get_store().get(include=["metadatas"])["metadatas"]
    return sorted({metadata["source"] for metadata in metadatas})


def get_retriever(k: int = config.TOP_K) -> VectorStoreRetriever:
    """Return a top-k similarity-search retriever."""
    return _get_store().as_retriever(search_type="similarity", search_kwargs={"k": k})


def reset_store() -> None:
    """Delete the whole collection."""
    _get_store().delete_collection()
