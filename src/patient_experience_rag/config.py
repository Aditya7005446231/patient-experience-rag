from dataclasses import dataclass
import os
from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    google_api_key: str
    gemini_model: str
    embedding_model: str
    chroma_dir: str
    collection_name: str
    top_k: int



def get_settings() -> Settings:
    embedding_model = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
    if embedding_model.startswith("models/"):
        embedding_model = embedding_model.split("models/", 1)[1]

    return Settings(
        google_api_key=os.getenv("GOOGLE_API_KEY", ""),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        embedding_model=embedding_model,
        chroma_dir=os.getenv("CHROMA_DIR", "./chroma_db"),
        collection_name=os.getenv("COLLECTION_NAME", "patient_reviews"),
        top_k=int(os.getenv("TOP_K", "6")),
    )
