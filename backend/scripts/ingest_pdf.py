"""Ingest the Lion commercial playbook PDF into the local Chroma vectorstore."""

from pathlib import Path
import sys


BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.rag_service import build_vectorstore  # noqa: E402


def main() -> None:
    build_vectorstore()
    print("[RAG] Ingestao concluida com sucesso.")


if __name__ == "__main__":
    main()
