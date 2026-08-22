from app.services.llm_service import llm_service

CATEGORIES = {"billing", "technical", "account_access", "out_of_scope"}

KEYWORDS = {
    "account_access": ("password", "login", "locked", "two-factor", "2fa", "email", "sign in"),
    "billing": ("charged", "charge", "billing", "payment", "refund", "subscription", "invoice", "price"),
    "technical": ("blank screen", "not loading", "application", "app", "error", "bug", "browser", "cache", "api"),
}


def classify(message: str) -> tuple[str, float]:
    normalized = message.lower()
    if "contract" in normalized or "enterprise" in normalized:
        return "out_of_scope", 0.31

    llm_result = llm_service.classify(message)
    category = llm_result.get("category")
    confidence = llm_result.get("confidence")
    if category in CATEGORIES and isinstance(confidence, (int, float)):
        return category, max(0.0, min(1.0, float(confidence)))

    scores = {category: sum(term in normalized for term in terms) for category, terms in KEYWORDS.items()}
    category, score = max(scores.items(), key=lambda item: item[1])
    if score == 0:
        return "out_of_scope", 0.25
    return category, min(0.92, 0.76 + (score - 1) * 0.06)