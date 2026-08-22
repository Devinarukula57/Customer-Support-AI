import json
import os

from app.config import LLM_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL

SYSTEM_PROMPT = """You are CloudDesk's Tier-1 customer support AI employee.
Answer customer questions using only the supplied knowledge base.
If the knowledge base does not contain enough information, do not guess.
Never claim an action was performed if it was not performed."""


class LLMService:
    def __init__(self, provider: str = LLM_PROVIDER):
        self.provider = provider

    def classify(self, message: str) -> dict:
        if self.provider == "openai" and OPENAI_API_KEY:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=OPENAI_API_KEY)
                response = client.chat.completions.create(
                    model=OPENAI_MODEL,
                    temperature=0,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT + " Return JSON with category and confidence. Categories: billing, technical, account_access, out_of_scope."},
                        {"role": "user", "content": message},
                    ],
                )
                return json.loads(response.choices[0].message.content)
            except Exception:
                pass
        return {}

    def answer(self, message: str, context: list[dict[str, str]]) -> str | None:
        if not context:
            return None
        if self.provider == "openai" and OPENAI_API_KEY:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=OPENAI_API_KEY)
                context_text = "\n\n".join(item["content"] for item in context)
                response = client.chat.completions.create(
                    model=OPENAI_MODEL,
                    temperature=0,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"Knowledge base:\n{context_text}\n\nQuestion: {message}"},
                    ],
                )
                return response.choices[0].message.content
            except Exception:
                pass
        return None


llm_service = LLMService()
