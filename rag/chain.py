"""Retrieval chain with follow-up handling and page sources."""
import re
from functools import lru_cache

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

from rag import config, store
from rag.prompts import ANSWER_PROMPT, CONDENSE_PROMPT


@lru_cache(maxsize=1)
def get_llm() -> ChatGoogleGenerativeAI:
    """Create the Gemini client once, failing clearly if the key is missing."""
    if not config.GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is missing. Add it to your .env file.")
    return ChatGoogleGenerativeAI(
        model=config.GEMINI_MODEL,
        google_api_key=config.GOOGLE_API_KEY,
        temperature=config.TEMPERATURE,
        max_retries=config.MAX_RETRIES,
    )


def condense(history: list[tuple[str, str]], question: str) -> str:
    """Turn a follow-up into a standalone question using (question, answer) history."""
    if not history:
        return question
    chat_history = "\n".join(f"User: {q}\nAssistant: {a}" for q, a in history)
    chain = CONDENSE_PROMPT | get_llm() | StrOutputParser()
    return chain.invoke({"chat_history": chat_history, "question": question}).strip()


def format_context(docs: list[Document]) -> str:
    """Join chunks, each prefixed with its number, file and page."""
    return "\n\n".join(
        f"[Chunk {n}: {d.metadata['source']}, p.{d.metadata['page']}]\n{d.page_content}"
        for n, d in enumerate(docs, start=1)
    )


def split_citations(reply: str, docs: list[Document]) -> tuple[str, list[Document]]:
    """Strip the closing CHUNKS line and return the answer and the chunks it cites."""
    match = re.search(r"\n\s*CHUNKS:([\d ,]*)$", reply)
    if not match:
        return reply, []
    numbers = dict.fromkeys(int(n) for n in re.findall(r"\d+", match.group(1)))
    cited = [docs[n - 1] for n in numbers if 0 < n <= len(docs)]
    return reply[: match.start()].strip(), cited[: config.MAX_SOURCE_CHUNKS]


def unique_sources(docs: list[Document]) -> list[dict]:
    """Return unique (source, page) pairs sorted by page."""
    pairs = {(d.metadata["source"], d.metadata["page"]) for d in docs}
    return [
        {"source": source, "page": page}
        for source, page in sorted(pairs, key=lambda p: (p[1], p[0]))
    ]


def ask(question: str, history: list[tuple[str, str]]) -> dict:
    """Answer a question from the indexed PDFs and report the pages used."""
    standalone = condense(history, question)
    docs = store.get_retriever().invoke(standalone)
    chain = ANSWER_PROMPT | get_llm() | StrOutputParser()
    reply = chain.invoke({"context": format_context(docs), "question": standalone}).strip()
    answer, cited = split_citations(reply, docs)
    sources = [] if config.NOT_FOUND in answer else unique_sources(cited)
    return {"answer": answer, "sources": sources, "standalone_question": standalone}
