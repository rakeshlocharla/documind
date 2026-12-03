"""Load a PDF and split it into chunks that remember their page."""
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag import config


def load_and_split(pdf_path: str, source_name: str) -> list[Document]:
    """Return overlapping chunks with `source` and 1-based `page` metadata."""
    pages = [
        Document(
            page_content=page.page_content,
            metadata={"source": source_name, "page": page.metadata["page"] + 1},
        )
        for page in PyPDFLoader(pdf_path).load()
        if page.page_content.strip()
    ]
    if not pages:
        raise ValueError("No text found — PDF may be scanned.")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )
    return splitter.split_documents(pages)
