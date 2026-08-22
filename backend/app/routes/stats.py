from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Conversation
from app.schemas.conversations import StatsResponse

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats", response_model=StatsResponse)
def stats(db: Session = Depends(get_db)) -> StatsResponse:
    total = db.scalar(select(func.count(Conversation.id))) or 0
    resolved = db.scalar(select(func.count(Conversation.id)).where(Conversation.status == "resolved")) or 0
    escalated = db.scalar(select(func.count(Conversation.id)).where(Conversation.status == "escalated")) or 0
    rows = db.execute(select(Conversation.category, func.count(Conversation.id)).group_by(Conversation.category)).all()
    return StatsResponse(total=total, resolved=resolved, escalated=escalated, categories={category: count for category, count in rows})
