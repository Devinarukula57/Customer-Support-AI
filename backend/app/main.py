from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database.database import Base, engine, get_db
from app.database.models import Conversation
from app.schemas.chat import ChatRequest, ChatResponse
from app.routes.conversations import router as conversations_router
from app.routes.stats import router as stats_router
from app.services.support_responder import respond

app = FastAPI(title="SupportAI API", version="0.1.0")
Base.metadata.create_all(bind=engine)
app.include_router(stats_router)
app.include_router(conversations_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "https://customer-support-ai-tymy.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "SupportAI API"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    result = respond(request.message)
    db.add(Conversation(
        user_message=request.message,
        category=result.category,
        confidence=result.confidence,
        answer=result.answer,
        status=result.status,
        source=result.source,
        escalation_reason=result.reason,
    ))
    db.commit()
    return ChatResponse(**result.__dict__)
