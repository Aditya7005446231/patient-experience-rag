from __future__ import annotations

import argparse

from patient_experience_rag.config import get_settings
from patient_experience_rag.vector_store import build_vector_store



def main() -> None:
    parser = argparse.ArgumentParser(description="Build persistent Chroma index from patient reviews CSV.")
    parser.add_argument("--csv", default="reviews.csv", help="Path to reviews CSV file")
    args = parser.parse_args()

    settings = get_settings()
    count = build_vector_store(settings=settings, csv_path=args.csv)
    print(f"Indexed {count} document chunks into collection '{settings.collection_name}'.")


if __name__ == "__main__":
    main()
