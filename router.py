
import re

from response_models import IntegrationResponse
from src.adapters.sql_adapter import ask_sql
from src.adapters.rag_adapter import ask_rag


SQL_KEYWORDS = {
    "sales", "revenue", "orders", "customers",
    "products", "payments", "delivery", "quantity",
    "profit", "discount", "category", "categories",
    "average", "total", "count", "highest", "lowest",
    "monthly", "daily", "weekly", "top selling",
    "best selling", "most ordered"
}

RAG_KEYWORDS = {
    "document", "documents", "pdf", "file", "files",
    "according to", "mentioned in", "according to the",
    "in the document", "in the pdf", "from the document",
    "from the file", "source", "citation", "policy",
    "manual", "uploaded"
}

OUT_OF_SCOPE_PATTERNS = (
    "capital of",
    "population of",
    "president of",
    "weather in",
    "latest news",
)

def classify_question(question: str) -> str:
    question = question.strip().lower()

    if not question:
        return "unsupported"

    sql_match = any(
        re.search(r"\b" + re.escape(word) + r"\b", question)
        for word in SQL_KEYWORDS
    )

    rag_match = any(
        phrase in question
        for phrase in RAG_KEYWORDS
    )

    comparison_match = any(
        phrase in question
        for phrase in (
            "compare",
            "difference between",
            "against the database",
            "and database",
            "and mysql",
        )
    )

    if sql_match and rag_match:
        return "mixed"

    if rag_match:
         return "rag"

    if sql_match:
        return "sql"

    if any(
        pattern in question
        for pattern in OUT_OF_SCOPE_PATTERNS
    ):
        return "unsupported"

    return "ambiguous"


def route_question(question: str) -> IntegrationResponse:
    question = question.strip()

    route = classify_question(question)

    if route == "sql":
        return ask_sql(question)

    if route == "rag":
        return ask_rag(question)

    if route == "mixed":
        return IntegrationResponse(
            route="mixed",
            question_type="mixed",
            answer=(
                "Your question requires both database and document "
                "information. Please separate it into two questions."
            ),
        )

    if route == "unsupported":
        return IntegrationResponse(
            route="unsupported",
            question_type="unsupported",
            answer="Please enter a valid question.",
        )

    return IntegrationResponse(
        route="ambiguous",
        question_type="ambiguous",
        answer=(
            "I could not identify whether this is a database or "
            "document question. Please clarify your question."
        ),
    )
