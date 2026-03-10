from __future__ import annotations

from pathlib import Path
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from .config import Settings
from .preprocessing import load_reviews_as_documents



def _get_embeddings(settings: Settings) -> GoogleGenerativeAIEmbeddings:
    if not settings.google_api_key:
        raise ValueError("GOOGLE_API_KEY is not set. Add it to your .env file.")

    return GoogleGenerativeAIEmbeddings(
        model=settings.embedding_model,
        google_api_key=settings.google_api_key,
    )



def get_vector_store(settings: Settings) -> Chroma:
    embeddings = _get_embeddings(settings)
    return Chroma(
        collection_name=settings.collection_name,
        embedding_function=embeddings,
        persist_directory=settings.chroma_dir,
    )



def build_vector_store(settings: Settings, csv_path: str) -> int:
    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    documents = load_reviews_as_documents(str(csv_file))
    vector_store = get_vector_store(settings)

    batch_size = 200
    for idx in range(0, len(documents), batch_size):
        vector_store.add_documents(documents[idx : idx + batch_size])

    return len(documents)



def get_retriever(settings: Settings):
    vector_store = get_vector_store(settings)
    return vector_store.as_retriever(search_kwargs={"k": settings.top_k})
