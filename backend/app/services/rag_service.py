from pathlib import Path
import re
from threading import Lock

from app.config import EMBEDDING_MODEL, KNOWLEDGE_BASE_DIR, RAG_TOP_K, USE_VECTOR_STORE


class RAGService:
    def __init__(self, knowledge_base_dir: Path = KNOWLEDGE_BASE_DIR):
        self.knowledge_base_dir = knowledge_base_dir
        self._lock = Lock()
        self._documents: list[dict[str, str]] = []
        self._vector_store = None
        self._initialized = False

    def initialize_vector_store(self) -> None:
        if self._initialized:
            return
        with self._lock:
            if self._initialized:
                return
            self._documents = self._load_documents()
            if not USE_VECTOR_STORE:
                self._initialized = True
                return
            try:
                from langchain_community.document_loaders import DirectoryLoader, TextLoader
                from langchain_community.embeddings import HuggingFaceEmbeddings
                from langchain_community.vectorstores import FAISS
                from langchain_text_splitters import RecursiveCharacterTextSplitter

                loaded = DirectoryLoader(
                    str(self.knowledge_base_dir), glob="*.md", loader_cls=TextLoader,
                    loader_kwargs={"encoding": "utf-8"},
                ).load()
                chunks = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100).split_documents(loaded)
                embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
                self._vector_store = FAISS.from_documents(chunks, embeddings)
            except Exception:
                self._vector_store = None
            self._initialized = True

    def retrieve_context(self, query: str) -> list[dict[str, str]]:
        self.initialize_vector_store()
        if self._vector_store:
            return [
                {"content": document.page_content, "source": Path(document.metadata.get("source", "")).name}
                for document in self._vector_store.similarity_search(query, k=RAG_TOP_K)
            ]
        return self._keyword_retrieve(query)

    def get_sources(self, query: str) -> list[str]:
        return list(dict.fromkeys(item["source"] for item in self.retrieve_context(query)))

    def _load_documents(self) -> list[dict[str, str]]:
        return [{"source": path.name, "content": path.read_text(encoding="utf-8")} for path in self.knowledge_base_dir.glob("*.md")]

    def _keyword_retrieve(self, query: str) -> list[dict[str, str]]:
        query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
        scored = []
        for document in self._documents:
            words = set(re.findall(r"[a-z0-9]+", document["content"].lower()))
            score = sum(any(query_word == word or query_word.rstrip("ed") == word.rstrip("ed") for word in words) for query_word in query_words)
            if score:
                scored.append((score, document))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [document for _, document in scored[:RAG_TOP_K]]


rag_service = RAGService()
