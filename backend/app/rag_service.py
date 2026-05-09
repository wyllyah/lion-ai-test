"""RAG service for the Lion AI commercial playbook."""

from pathlib import Path
from functools import lru_cache

from app.config import settings


COLLECTION_NAME = "lion_playbook"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
MAX_RELEVANCE_DISTANCE = 1.2


class LocalSentenceTransformerEmbeddings:
    """Local embeddings adapter used by Chroma."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def embed_query(self, text: str) -> list[float]:
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()


def _backend_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _resolve_backend_path(path_value: str) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return _backend_root() / path


@lru_cache(maxsize=1)
def _get_embeddings():
    return LocalSentenceTransformerEmbeddings()


def _get_chroma_collection(reset: bool = False):
    import chromadb

    vectorstore_path = _resolve_backend_path(settings.VECTORSTORE_PATH)
    vectorstore_path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(vectorstore_path))

    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

    return client.get_or_create_collection(COLLECTION_NAME)


def load_pdf(pdf_path: str | None = None):
    """Load the configured playbook PDF."""

    from langchain_community.document_loaders import PyPDFLoader

    resolved_pdf_path = _resolve_backend_path(pdf_path or settings.PDF_PATH)
    print(f"[RAG] Processando PDF: {resolved_pdf_path}")

    if not resolved_pdf_path.exists():
        raise FileNotFoundError(f"PDF nao encontrado: {resolved_pdf_path}")

    loader = PyPDFLoader(str(resolved_pdf_path))
    return loader.load()


def split_documents(documents: list):
    """Split PDF pages into smaller searchable chunks."""

    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    print(f"[RAG] Chunks criados: {len(chunks)}")
    return chunks


def build_vectorstore(pdf_path: str | None = None):
    """Create or update the local Chroma vector database from the playbook PDF."""

    documents = load_pdf(pdf_path)
    chunks = split_documents(documents)

    collection = _get_chroma_collection(reset=True)
    embeddings = _get_embeddings()
    texts = [chunk.page_content for chunk in chunks]
    metadatas = [
        {
            "source": str(chunk.metadata.get("source", "")),
            "page": int(chunk.metadata.get("page", 0)),
        }
        for chunk in chunks
    ]
    ids = [f"chunk-{index}" for index in range(len(chunks))]

    if texts:
        collection.add(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings.embed_documents(texts),
        )

    vectorstore_path = _resolve_backend_path(settings.VECTORSTORE_PATH)
    print(f"[RAG] Base vetorial salva em: {vectorstore_path}")
    return collection


def retrieve_context(query: str, top_k: int = 4) -> list[str]:
    """Search the vector database and return relevant playbook excerpts."""

    print(f"[RAG] Busca RAG feita para: {query}")

    try:
        collection = _get_chroma_collection()
        embeddings = _get_embeddings()
        results = collection.query(
            query_embeddings=[embeddings.embed_query(query)],
            n_results=top_k,
            include=["documents", "distances"],
        )
    except Exception as exc:
        print(f"[RAG] Nao foi possivel buscar contexto: {exc}")
        return []

    documents = results.get("documents", [[]])[0]
    distances = results.get("distances", [[]])[0]
    excerpts = [
        document.strip()
        for document, distance in zip(documents, distances)
        if document and document.strip() and distance <= MAX_RELEVANCE_DISTANCE
    ]
    print(f"[RAG] Trechos relevantes encontrados: {len(excerpts)}")
    return excerpts


def format_context(excerpts: list[str]) -> str:
    """Format retrieved excerpts as a compact prompt context."""

    return "\n\n---\n\n".join(excerpts)


class RAGService:
    """Small wrapper kept for compatibility with earlier project stages."""

    def __init__(self, pdf_path: str | None = None, vectorstore_path: str | None = None):
        self.pdf_path = pdf_path or settings.PDF_PATH
        self.vectorstore_path = vectorstore_path or settings.VECTORSTORE_PATH

    def load_pdf(self, pdf_path: str | None = None):
        return load_pdf(pdf_path or self.pdf_path)

    def vectorize_content(self) -> None:
        build_vectorstore(self.pdf_path)

    def retrieve_context(self, query: str, top_k: int = 5) -> list[str]:
        return retrieve_context(query, top_k)
