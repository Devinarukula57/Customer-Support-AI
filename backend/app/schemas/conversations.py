from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ConversationRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_message: str
    category: str
    confidence: float
    answer: str | None
    status: str
    source: str | None
    escalation_reason: str | None
    created_at: datetime


class StatsResponse(BaseModel):
    total: int
    resolved: int
    escalated: int
    categories: dict[str, int]
