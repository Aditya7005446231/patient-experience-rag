from __future__ import annotations

from pathlib import Path
import sys

import gradio as gr

ROOT = Path(__file__).parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from patient_experience_rag.config import get_settings
from patient_experience_rag.insights import build_issue_summary
from patient_experience_rag.rag_chain import answer_question, get_llm
from patient_experience_rag.vector_store import build_vector_store, get_retriever, get_vector_store


settings = get_settings()



def ensure_index() -> str:
    vector_store = get_vector_store(settings)
    existing = vector_store.get(limit=1)
    if existing.get("ids"):
        return "Index already exists and is ready."

    csv_path = ROOT / "reviews.csv"
    if not csv_path.exists():
        return "reviews.csv not found in project root."

    count = build_vector_store(settings=settings, csv_path=str(csv_path))
    return f"Built new index with {count} chunks."



def query_rag(question: str) -> str:
    if not question.strip():
        return "Please enter a question."

    retriever = get_retriever(settings)
    llm = get_llm(settings)
    result = answer_question(query=question, retriever=retriever, llm=llm)
    return str(result["answer"])



def generate_ops_summary() -> str:
    csv_path = ROOT / "reviews.csv"
    return build_issue_summary(str(csv_path), top_n=5)


with gr.Blocks(title="Patient Experience Analytics Engine") as demo:
    gr.Markdown("# Patient Experience Analytics Engine")
    gr.Markdown("Evidence-based RAG insights for hospital operations teams.")

    with gr.Tab("RAG Q&A"):
        question = gr.Textbox(label="Ask an operational question", lines=2)
        ask_btn = gr.Button("Analyze")
        answer_box = gr.Markdown(label="Response")
        ask_btn.click(fn=query_rag, inputs=question, outputs=answer_box)

    with gr.Tab("Ops Snapshot"):
        snapshot_btn = gr.Button("Generate Top Issues")
        snapshot_out = gr.Textbox(label="Issue Summary", lines=12)
        snapshot_btn.click(fn=generate_ops_summary, inputs=None, outputs=snapshot_out)

    with gr.Tab("Index Management"):
        build_btn = gr.Button("Build / Verify Vector Index")
        build_out = gr.Textbox(label="Index Status")
        build_btn.click(fn=ensure_index, inputs=None, outputs=build_out)


if __name__ == "__main__":
    demo.launch()
