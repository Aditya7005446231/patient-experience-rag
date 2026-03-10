from __future__ import annotations

from typing import Iterable
import pandas as pd
from langchain_core.documents import Document


CATEGORY_RULES: dict[str, list[str]] = {
    "wait_time": ["wait", "delay", "slow", "long time", "queue"],
    "communication": ["communication", "explain", "informed", "confusion"],
    "staff_behavior": ["nurse", "staff", "doctor", "rude", "caring", "supportive"],
    "facilities": ["facility", "equipment", "outdated", "clean", "room"],
    "noise_rest": ["noise", "loud", "rest", "sleep", "hallway"],
    "administration": ["check-in", "discharge", "administrative", "billing", "process"],
    "food_amenities": ["cafeteria", "food", "meal", "parking", "entertainment"],
}

NEGATIVE_TERMS = {
    "disappointing",
    "frustrating",
    "lacking",
    "subpar",
    "outdated",
    "confusion",
    "overwhelmed",
    "uneasy",
    "lost",
}



def _detect_category(text: str) -> str:
    lowered = text.lower()
    best_category = "general_experience"
    best_hits = 0

    for category, terms in CATEGORY_RULES.items():
        hits = sum(term in lowered for term in terms)
        if hits > best_hits:
            best_hits = hits
            best_category = category

    return best_category



def _detect_severity(text: str) -> str:
    lowered = text.lower()
    negative_hits = sum(term in lowered for term in NEGATIVE_TERMS)
    if negative_hits >= 2:
        return "high"
    if negative_hits == 1:
        return "medium"
    return "low"



def _chunk_text(text: str, chunk_size: int = 450, overlap: int = 60) -> Iterable[str]:
    if len(text) <= chunk_size:
        yield text
        return

    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        yield text[start:end]
        if end == len(text):
            break
        start = end - overlap



def load_reviews_as_documents(csv_path: str) -> list[Document]:
    df = pd.read_csv(csv_path)
    required_columns = {"review_id", "review", "hospital_name", "physician_name"}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in CSV: {sorted(missing)}")

    documents: list[Document] = []
    for row in df.itertuples(index=False):
        review_id = str(getattr(row, "review_id"))
        review_text = str(getattr(row, "review"))
        category = _detect_category(review_text)
        severity = _detect_severity(review_text)

        for chunk_idx, chunk in enumerate(_chunk_text(review_text)):
            metadata = {
                "review_id": review_id,
                "visit_id": str(getattr(row, "visit_id", "")),
                "hospital_name": str(getattr(row, "hospital_name", "")),
                "physician_name": str(getattr(row, "physician_name", "")),
                "patient_name": str(getattr(row, "patient_name", "")),
                "category": category,
                "severity": severity,
                "source": f"review-{review_id}-chunk-{chunk_idx}",
            }
            documents.append(Document(page_content=chunk, metadata=metadata))

    return documents
