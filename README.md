# DocuMind

Upload one or more PDFs and ask questions about them in plain English.

- Answers come only from the PDF content.
- Every answer shows the file and page numbers retrieved for it.
- If the PDFs do not contain the answer, it replies `Not found in the document.`
- Follow-up questions such as "What about its price?" work.

## Demo

> _Placeholder: add a 20–30 second GIF of the full flow, plus screenshots of an answer with sources,
> a "Not found" reply and a follow-up question._

## Architecture

```
            ┌──────────── INGEST (once per PDF) ─────────────┐
 PDF ──► PyPDFLoader ──► Splitter (1000/200) ──► HF embeddings ──► ChromaDB
            └────────────────────────────────────────────────┘

            ┌──────────── QUERY (every question) ────────────┐
 Question + chat history
     │
     ▼
 Condense to standalone question ──► Retriever (top-4) ──► Prompt + chunks
                                                              │
                                                              ▼
                                                           Gemini
                                                              │
                                                              ▼
                                       Answer + page sources  OR  "Not found in the document."
            └────────────────────────────────────────────────┘
```

## Tech stack

| Part | Choice |
|------|--------|
| Language | Python 3.10–3.12 |
| Orchestration | LangChain (LCEL runnables) |
| PDF loading | `pypdf` through `PyPDFLoader` |
| Embeddings | Hugging Face `sentence-transformers/all-MiniLM-L6-v2`, runs locally |
| Vector database | ChromaDB, saved in `./chroma_db` |
| LLM | Google Gemini, `gemini-3.5-flash-lite` by default |
| UI | Streamlit |
| Tests | pytest, reportlab |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then paste your GOOGLE_API_KEY
```

Get a free key at <https://aistudio.google.com/apikey>. To use a different model, set `GEMINI_MODEL`
in `.env`. The first run downloads the embedding model.

## Run

```bash
python scripts/smoke_test.py     # check it works without the UI
streamlit run app.py             # opens http://localhost:8501
```

Upload a PDF in the sidebar, click **Process PDFs**, then ask a question.

Run the tests with `pytest -q`. The tests that call Gemini are skipped if `GOOGLE_API_KEY` is not set.

## How it works

1. **Ingest** (`rag/ingest.py`): each page is read and split into chunks of 1000 characters with a
   200-character overlap. Each chunk keeps its file name and page number.
2. **Store** (`rag/store.py`): chunks are embedded locally and saved in ChromaDB. A file name that is
   already indexed is skipped.
3. **Condense** (`rag/chain.py`): with chat history, a follow-up is rewritten as a standalone question.
4. **Retrieve**: the 4 chunks most similar to the question are fetched.
5. **Answer** (`rag/prompts.py`): Gemini answers from those chunks only.
6. **Cite**: page numbers come from chunk metadata, not from the model. A "not found" reply has none.

Settings live in `rag/config.py`.

## Limitations

- Scanned (image-only) PDFs are not supported because there is no OCR.
- Sources list every page among the retrieved chunks, so some may not have contributed to the answer.
- Files are identified by name. To replace a file with a new version of the same name, use
  **Reset documents** first.
- Only the top 4 chunks are used, so "summarise the whole document" questions give partial answers.
- Grounding relies on the prompt, so it is not a hard guarantee.
- The default model uses fixed sampling settings and ignores `temperature=0`, so wording can vary.
- The index is shared by everyone using the same running app. It is built for a single user.
- Retrieved text and questions are sent to the Gemini API. Do not upload documents that must stay local.

## Future work

- OCR for scanned PDFs.
- Remove single files from the index.
- Cite only the chunks the answer used, with highlighted snippets.
- Separate document collections per user.
- Streaming answers.
