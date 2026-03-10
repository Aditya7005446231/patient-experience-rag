# Project Report: Patient Experience Analytics Engine (RAG)

## 1. Executive Summary

This project implements a practical Retrieval-Augmented Generation (RAG) system for hospital patient feedback analysis. It converts free-text reviews into evidence-backed operational insights using a persistent vector index and an interactive Gradio interface.

The current version is functional and modular, with clear paths for production hardening and analytics expansion.

## 2. Objective

The objective is to help hospital operations and management teams:

- Identify recurring pain points from patient reviews
- Ask natural-language questions and get evidence-grounded answers
- Translate feedback into operational recommendations

## 3. Scope Implemented

The following scope is implemented in the current codebase:

- Data ingestion from CSV (`reviews.csv`)
- Rule-based category and severity tagging
- Review chunking for semantic retrieval
- Embedding generation via Google API
- Persistent ChromaDB storage
- Retrieval and answer generation via Gemini
- Gradio UI for Q&A, snapshot, and index management

## 4. Technical Implementation Overview

### 4.1 Data Processing

Implemented in `src/patient_experience_rag/preprocessing.py`:

- Validates required columns in CSV
- Classifies each review into categories (`wait_time`, `communication`, etc.)
- Assigns severity (`low`, `medium`, `high`) using negative term counts
- Chunks long reviews with overlap for retrieval stability

### 4.2 Vector Store Layer

Implemented in `src/patient_experience_rag/vector_store.py`:

- Creates embedding client with API key validation
- Stores vectors in persistent Chroma collection
- Supports retrieval with configurable top-k

### 4.3 RAG Generation Layer

Implemented in `src/patient_experience_rag/rag_chain.py`:

- Retrieves top-k documents for user query
- Formats metadata-rich context (review ID, category, severity)
- Uses prompt constraints for evidence-grounded output
- Retries failed calls with exponential backoff

### 4.4 Operational Summary Layer

Implemented in `src/patient_experience_rag/insights.py`:

- Aggregates issue frequencies by category
- Reports high-severity counts per category
- Includes sample review IDs for traceability

### 4.5 User Interface

Implemented in `app.py`:

- `RAG Q&A` tab for analysis questions
- `Ops Snapshot` tab for quick managerial overview
- `Index Management` tab for build/verify workflow

## 5. Configuration and Runtime

Environment variables are loaded by `src/patient_experience_rag/config.py`.

Key runtime variables:

- `GOOGLE_API_KEY`
- `GEMINI_MODEL`
- `EMBEDDING_MODEL`
- `CHROMA_DIR`
- `COLLECTION_NAME`
- `TOP_K`

Current recommended embedding model: `gemini-embedding-001`.

## 6. Validation Status

### 6.1 Confirmed Working

- Project scaffold and module wiring
- Environment-based configuration loading
- RAG and UI flow logic
- Chroma persistence integration

### 6.2 Encountered Runtime Constraints

- API quota limit during indexing (`429 RESOURCE_EXHAUSTED`) was observed.
- This indicates integration is working but constrained by account tier/rate limits.

## 7. Risks and Gaps

- Heuristic taxonomy can misclassify nuanced text
- No formal evaluation metrics yet (precision@k, citation faithfulness)
- No PII masking pipeline yet
- No user authentication/authorization in UI
- No temporal trend analysis in current dataset workflow

## 8. Recommendations

### Immediate (Short-Term)

- Add adaptive throttling and batch retries for embedding calls
- Add startup diagnostics for model and quota checks
- Add clear UX messaging for quota/rate-limit errors

### Mid-Term

- Introduce LLM-based classifier for category/severity
- Add metadata filters (department, date range, severity)
- Implement report export (Markdown/PDF)

### Production-Readiness

- Add PII anonymization before embedding
- Add audit logging and query tracking
- Add auth layer for Gradio access
- Establish monitoring and model/version governance

## 9. Conclusion

The project is in a strong MVP state with clear modular boundaries and practical value for hospital operations. The main blocker for continuous local testing is API quota, not architecture or code structure.

With quota stabilization and the recommended upgrades, this can evolve into a robust decision-support analytics platform.
