from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["billing", "technical", "account_access", "out_of_scope"]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str | None
    category: Category
    confidence: float = Field(ge=0, le=1)
    status: Literal["resolved", "escalated"]
    source: str | None = None
    escalated: bool = False
    reason: str | None = None
