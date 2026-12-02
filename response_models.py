
from typing import Any, Literal

from pydantic import BaseModel, Field


class Source(BaseModel):
    citation_id: str
    source: str
    chunk_index: str | int
    page_label: str | None = None


class IntegrationResponse(BaseModel):
    route: Literal["sql", "rag", "mixed", "ambiguous", "unsupported"]
    question_type: str

    answer: str
    result_data: Any = None
    sources: list[Source] = Field(default_factory=list)
    usage_data: dict[str, Any] | None = None
    error: str | None = None
