"""DocuMind Streamlit chat UI."""
import logging
import tempfile
from pathlib import Path

import streamlit as st

from rag import config, store
from rag.chain import ask
from rag.ingest import load_and_split

MISSING_KEY = "GOOGLE_API_KEY is missing. Add it to your .env file, then restart the app."


def process_upload(upload) -> None:
    """Index one uploaded PDF and report the outcome."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(upload.getvalue())
    try:
        added = store.add_documents(load_and_split(tmp.name, upload.name))
        if added:
            st.success(f"Indexed {upload.name} ({added} chunks).")
        else:
            st.info(f"{upload.name} is already indexed.")
    except ValueError as error:
        logging.exception("Could not process %s", upload.name)
        st.error(f"{upload.name}: {error}")
    except Exception:
        logging.exception("Could not process %s", upload.name)
        st.error(f"Could not read {upload.name}. Check that it is a valid, unlocked PDF.")
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def indexed_files() -> list[str]:
    """List indexed files, showing an error if the database cannot be opened."""
    try:
        return store.list_sources()
    except Exception:
        logging.exception("Could not open the document database")
        st.error(f"Could not open the document database. Delete {config.PERSIST_DIR} and restart.")
        return []


def reset_documents() -> None:
    """Remove all indexed documents and the chat about them."""
    try:
        store.reset_store()
        st.session_state.messages = []
    except Exception:
        logging.exception("Could not reset the document database")
        st.error("Could not reset the documents. Restart the app and try again.")


def clear_chat() -> None:
    """Forget the chat history."""
    st.session_state.messages = []


def render_sidebar() -> list[str]:
    """Draw the sidebar and return the indexed file names."""
    with st.sidebar:
        st.title("📄 DocuMind")
        uploads = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
        if st.button("Process PDFs", type="primary"):
            if uploads:
                with st.spinner("Reading and indexing..."):
                    for upload in uploads:
                        process_upload(upload)
            else:
                st.warning("Choose at least one PDF first.")

        st.button("Clear chat", on_click=clear_chat)
        st.button("Reset documents", on_click=reset_documents)

        files = indexed_files()
        st.subheader("Indexed files")
        if files:
            for name in files:
                st.text(name)
        else:
            st.caption("None yet.")
    return files


def format_sources(sources: list[dict]) -> str:
    """Format sources as 'file.pdf — p. 2, p. 5', grouped by file."""
    pages: dict[str, list[str]] = {}
    for item in sources:
        pages.setdefault(item["source"], []).append(f"p. {item['page']}")
    return "; ".join(f"{name} — {', '.join(found)}" for name, found in pages.items())


def render_message(message: dict) -> None:
    """Draw one chat message with its sources, if any."""
    with st.chat_message(message["role"]):
        # Escape "$" so that prices are not rendered as LaTeX.
        st.markdown(message["content"].replace("$", "\\$"))
        if message.get("sources"):
            st.caption(f"📌 Sources: {format_sources(message['sources'])}")


def chat_history() -> list[tuple[str, str]]:
    """Return past (question, answer) pairs."""
    messages = st.session_state.messages
    return [(q["content"], a["content"]) for q, a in zip(messages[::2], messages[1::2])]


def handle_question(question: str) -> None:
    """Answer a question and add the exchange to the history."""
    user_message = {"role": "user", "content": question}
    render_message(user_message)
    try:
        with st.spinner("Thinking..."):
            result = ask(question, chat_history())
    except Exception:
        logging.exception("Could not answer the question")
        st.error(
            "Could not get an answer from Gemini. Check your API key, model name, "
            "internet connection and rate limit, then try again."
        )
        return
    reply = {"role": "assistant", "content": result["answer"], "sources": result["sources"]}
    render_message(reply)
    st.session_state.messages += [user_message, reply]


def main() -> None:
    """Run the app."""
    st.set_page_config(page_title="DocuMind", page_icon="📄")
    st.session_state.setdefault("messages", [])
    files = render_sidebar()

    for message in st.session_state.messages:
        render_message(message)

    if not config.GOOGLE_API_KEY:
        st.error(MISSING_KEY)
    elif not files:
        st.info("Upload and process a PDF first.")

    ready = bool(files and config.GOOGLE_API_KEY)
    question = st.chat_input("Ask about your PDFs...", disabled=not ready)
    if question:
        handle_question(question)


main()
