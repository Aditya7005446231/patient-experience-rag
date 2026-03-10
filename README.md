# Patient Experience Analytics Engine (RAG)

An evidence-first Retrieval-Augmented Generation (RAG) system for transforming free-text patient feedback into operational insights for hospital leadership.

This project uses LangChain + Gemini + ChromaDB and provides a Gradio UI for non-technical users.

## What Is RAG?

RAG means **Retrieval-Augmented Generation**. It combines search + LLM response generation.

### RAG 1: Retrieval

The system first searches your knowledge base (patient reviews in this project) and finds the most relevant pieces of text for the user question.

![RAG 1 - Retrieval](rag1.png)

### RAG 2: Augmentation

Those retrieved text chunks are attached as context to the prompt. This gives the model grounded evidence to reason on, instead of relying only on general memory.

![RAG 2 - Augmentation](rag2.png)

### RAG 3: Generation

The LLM then generates a final answer using that provided context. In this project, answers are structured for hospital operations and include evidence-oriented output.

![RAG 3 - Generation](rag3.png)

Why this matters:

- Reduces hallucination risk
- Improves domain-specific accuracy
- Makes responses easier to justify with evidence

## Why This Project

Hospitals collect large volumes of patient comments, but unstructured feedback is hard to convert into actionable decisions. This project bridges that gap by:

- Semantically indexing patient reviews
- Retrieving relevant evidence for each management question
- Generating structured, citation-focused recommendations
- Exposing a simple operational dashboard

## Key Capabilities

- Persistent vector indexing from `reviews.csv`
- Semantic retrieval over patient feedback
- RAG-generated answers with evidence citation guidance
- Lightweight issue taxonomy (`category`, `severity`) in metadata
- Operational snapshot of top complaint themes
- Gradio interface with 3 tabs: Q&A, Ops Snapshot, and Index Management

## Tech Stack

- Language: Python 3.10+
- Framework: LangChain (LCEL-compatible flow)
- LLM: Google Gemini (`gemini-2.0-flash` by default)
- Embeddings: Google Gemini Embeddings (`gemini-embedding-001`)
- Vector DB: ChromaDB (persistent local directory)
- Frontend: Gradio

## Architecture

1. Ingestion:
`reviews.csv` is loaded and validated.

2. Enrichment:
Each review is assigned heuristic metadata:
- `category` (wait time, communication, facilities, etc.)
- `severity` (low/medium/high)

3. Chunking:
Long reviews are split into overlapping chunks for better retrieval quality.

4. Embedding + Storage:
Chunks are embedded and stored in persistent Chroma collection.

5. Retrieval:
Top-k relevant chunks are fetched for each user question.

6. Generation:
Gemini synthesizes a structured response constrained to retrieved evidence.

7. UI:
Gradio exposes operations-focused interactions for management teams.

## Repository Layout

- `app.py`: Gradio application entrypoint
- `reviews.csv`: input dataset
- `scripts/build_index.py`: CLI indexing utility
- `src/patient_experience_rag/config.py`: environment/config loader
- `src/patient_experience_rag/preprocessing.py`: CSV loading, taxonomy tagging, chunking
- `src/patient_experience_rag/vector_store.py`: Chroma + embedding setup + retriever
- `src/patient_experience_rag/rag_chain.py`: retrieval + prompt + Gemini generation
- `src/patient_experience_rag/insights.py`: top issue aggregation for snapshot mode
- `.env.example`: required environment variable template

## Prerequisites

- Python 3.10+
- Valid Google AI API key with Gemini access
- Internet connectivity for LLM/embedding API calls

## Setup

### Windows PowerShell

```powershell
cd "c:\Users\Aditya Rai\OneDrive\Desktop\RAG"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
copy .env.example .env
```

### Bash (Git Bash / WSL)

```bash
cd "c:/Users/Aditya Rai/OneDrive/Desktop/RAG"
python -m venv .venv
source .venv/Scripts/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
cp .env.example .env
```

## Environment Variables

Edit `.env` in project root.

```env
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-2.0-flash
EMBEDDING_MODEL=gemini-embedding-001
CHROMA_DIR=./chroma_db
COLLECTION_NAME=patient_reviews
TOP_K=6
```

Notes:
- Do not put secrets in source files.
- `EMBEDDING_MODEL` can be set with or without `models/` prefix; the app normalizes it.

## How To Run

1. Build index:

```bash
python scripts/build_index.py --csv reviews.csv
```

2. Start application:

```bash
python app.py
```

3. Open the local Gradio URL printed in terminal.

## Gradio Tabs

- `RAG Q&A`:
Ask management questions and receive structured analysis.

- `Ops Snapshot`:
Generate top issue categories and high-severity counts.

- `Index Management`:
Verify existing index or build one if not present.

## UI Demonstration

### UI 1

![UI 1 - RAG Q&A and operational interface](ui1.png)

### UI 2

![UI 2 - Additional app view and workflow demonstration](ui2.png)

## Prompt and Response Contract

The system prompt in `src/patient_experience_rag/rag_chain.py` enforces:

- Concise management-style output
- Evidence-only reasoning from retrieved docs
- Clear fallback when evidence is insufficient
- Evidence section with review citation format

Expected response sections:
- `Summary`
- `Operational Insights`
- `Recommended Actions`
- `Evidence`

## Data Schema Expectations

Required columns in CSV:
- `review_id`
- `review`
- `hospital_name`
- `physician_name`

Optional fields are safely handled if present:
- `visit_id`
- `patient_name`

## Troubleshooting

### `GOOGLE_API_KEY is not set`

- Ensure `.env` exists at project root.
- Ensure key name is exactly `GOOGLE_API_KEY`.

### Embedding model `NOT_FOUND` (404)

- Use `EMBEDDING_MODEL=gemini-embedding-001`.

### `RESOURCE_EXHAUSTED` (429)

- You hit API quota/rate limits.
- Wait and retry, reduce indexing frequency, or use a higher quota plan.

### Import issues in editor

- Run `pip install -e .` inside active virtual environment.
- Make sure VS Code interpreter points to `.venv`.

## Security and Privacy Notes

- Never commit `.env`.
- Rotate API keys if exposed.
- For production hospital workloads, add PII redaction before embedding.
- Add authentication before exposing Gradio beyond localhost.

## Current Limitations

- Category and severity tagging are heuristic (keyword-based).
- No date-based trend analysis yet.
- No automated eval pipeline for retrieval quality.
- No access control/user roles in UI.

## Suggested Next Upgrades

- Metadata-aware filtering by department and date
- Weekly trend detection and alerting
- LLM-based classifier for issue taxonomy
- Evaluation suite: precision@k, citation faithfulness, hallucination checks
- Report export (Markdown/PDF) for leadership briefings

## License

Add your preferred license (MIT/Apache-2.0 recommended for open projects).
