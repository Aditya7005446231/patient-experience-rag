from __future__ import annotations

from typing import Any

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import Settings


SYSTEM_PROMPT = """
You are a hospital operations analyst.
Answer with a concise and professional style for non-technical management.
Only use evidence from the provided patient reviews.
If evidence is insufficient, clearly say so.
Always include a section called Evidence that cites review IDs in the format [review_id:123].
""".strip()



def get_llm(settings: Settings) -> ChatGoogleGenerativeAI:
    if not settings.google_api_key:
        raise ValueError("GOOGLE_API_KEY is not set. Add it to your .env file.")

    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.google_api_key,
        temperature=0.2,
    )



def _format_context(docs: list[Document]) -> str:
    lines = []
    for i, doc in enumerate(docs, start=1):
        review_id = doc.metadata.get("review_id", "unknown")
        category = doc.metadata.get("category", "unknown")
        severity = doc.metadata.get("severity", "unknown")
        lines.append(
            f"[{i}] review_id={review_id}, category={category}, severity={severity}\n{doc.page_content}"
        )
    return "\n\n".join(lines)


@retry(wait=wait_exponential(multiplier=1, min=2, max=20), stop=stop_after_attempt(4), reraise=True)
def answer_question(query: str, retriever: Any, llm: ChatGoogleGenerativeAI) -> dict[str, Any]:
    docs = retriever.invoke(query)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            (
                "human",
                "Question: {query}\n\nRetrieved reviews:\n{context}\n\n"
                "Return sections: Summary, Operational Insights, Recommended Actions, Evidence.",
            ),
        ]
    )

    context = _format_context(docs)
    response = (prompt | llm).invoke({"query": query, "context": context})

    return {
        "answer": response.content,
        "documents": docs,
    }
