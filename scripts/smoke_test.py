"""CLI check: ingest the sample PDF, ask three questions and print the results."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from conftest import SAMPLE_PDF, build_sample_pdf  # noqa: E402
from rag import config, store  # noqa: E402
from rag.chain import ask  # noqa: E402
from rag.ingest import load_and_split  # noqa: E402


def show(label: str, question: str, history: list[tuple[str, str]]) -> dict:
    """Ask one question and print the result."""
    result = ask(question, history)
    print(f"\n[{label}]")
    print(f"Q: {question}")
    if result["standalone_question"] != question:
        print(f"Standalone: {result['standalone_question']}")
    print(f"A: {result['answer']}")
    print(f"Sources: {result['sources']}")
    return result


def run() -> bool:
    """Run the three questions and return whether all behaved as expected."""
    store.add_documents(load_and_split(str(build_sample_pdf(SAMPLE_PDF)), SAMPLE_PDF.name))
    page_two = {"source": SAMPLE_PDF.name, "page": 2}

    first_question = "What is the flight time of the Zorvex X1?"
    first = show("answerable", first_question, [])
    missing = show("not found", "What is the capital of Japan?", [])
    follow_up = show("follow-up", "What about its price?", [(first_question, first["answer"])])

    checks = {
        "answerable": "47" in first["answer"] and page_two in first["sources"],
        "not found": missing["answer"] == config.NOT_FOUND and not missing["sources"],
        "follow-up": "82,000" in follow_up["answer"] and page_two in follow_up["sources"],
    }
    print()
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    return all(checks.values())


def main() -> int:
    """Run against a throwaway store so the app's documents are left alone."""
    sys.stdout.reconfigure(encoding="utf-8")
    if not config.GOOGLE_API_KEY:
        print("GOOGLE_API_KEY is missing. Add it to your .env file.")
        return 1
    # Chroma keeps its files open on Windows, so cleanup errors are ignored.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        config.PERSIST_DIR = tmp
        return 0 if run() else 1


if __name__ == "__main__":
    sys.exit(main())
