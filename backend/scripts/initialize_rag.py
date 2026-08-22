from app.services.rag_service import rag_service


if __name__ == "__main__":
    rag_service.initialize_vector_store()
    sources = [document["source"] for document in rag_service._documents]
    mode = "FAISS + sentence-transformers" if rag_service._vector_store else "local keyword fallback"
    print(f"RAG initialized using {mode}.")
    print(f"Knowledge sources: {', '.join(sources)}")
