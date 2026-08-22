from dataclasses import dataclass

from app.config import CONFIDENCE_THRESHOLD
from app.services.classifier import classify
from app.services.llm_service import llm_service
from app.services.rag_service import rag_service


@dataclass
class SupportResult:
    answer: str | None
    category: str
    confidence: float
    status: str
    source: str | None = None
    escalated: bool = False
    reason: str | None = None


FALLBACK_ANSWERS = {
    "account_access": "To reset your CloudDesk password, select Forgot password on the login screen and follow the email instructions. If your account is locked, contact support for help restoring access.",
    "billing": "CloudDesk billing questions are handled from your account billing settings. You can update your payment method there. For duplicate charges or failed payments, contact support with the invoice details so the billing team can investigate.",
    "technical": "If CloudDesk is not loading or shows a blank screen, refresh the page, clear your browser cache, and try a supported modern browser. If the problem continues, contact support with the error details.",
}


def respond(message: str) -> SupportResult:
    category, confidence = classify(message)
    context = rag_service.retrieve_context(message)
    sources = rag_service.get_sources(message)
    answer = llm_service.answer(message, context)

    if category == "out_of_scope" or confidence < CONFIDENCE_THRESHOLD or not context:
        return SupportResult(
            answer=None,
            category=category,
            confidence=confidence,
            status="escalated",
            escalated=True,
            reason="The support knowledge base does not contain enough information to answer this question reliably.",
        )

    return SupportResult(
        answer=answer or FALLBACK_ANSWERS[category],
        category=category,
        confidence=confidence,
        status="resolved",
        source=sources[0] if sources else f"{category}.md",
    )
