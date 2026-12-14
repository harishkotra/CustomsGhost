"""Provider configuration for the published TIDE RAG judge council."""
import math
import os

from .generation import Model
from .settings import read_json, write_json

ROUTER = "https://openrouter.ai/api/v1"
GEMINI = "https://generativelanguage.googleapis.com/v1beta"
# USD per million tokens, as checked on 2026-12-13. Verify billing and project limits.
RATES = {
    "gemini-3.5-flash": (1.50, 9.00),
    "anthropic/claude-opus-4.6": (5.00, 25.00),
    "openai/gpt-5.1": (1.25, 10.00),
    "openai/gpt-5.2": (1.75, 14.00),
}


class SpendLimitReached(Exception):
    """Stop before launching the next request under the local estimate."""


class SpendLedger:
    """Reserve estimated cost before a serial request; settle on reported usage."""

    def __init__(self, path, cap):
        if not math.isfinite(cap) or cap <= 0:
            raise ValueError("Set MAX_RUN_BUDGET_USD to an explicitly approved positive amount")
        self.path = path
        self.cap = cap
        self.amount = read_json(path)["estimated_reserved_usd"] if path.exists() else 0.0

    def adjust(self, amount, *, settled=False):
        updated = max(0.0, self.amount + amount)
        if not settled and updated > self.cap:
            raise SpendLimitReached(
                f"Estimated spend/reservations ${self.amount:.2f}; next request would exceed the ${self.cap:.2f} limit"
            )
        write_json(self.path, {"estimated_reserved_usd": updated})
        self.amount = updated

def gemini_schema(value):
    """Translate standard JSON Schema type names to Gemini's REST Schema enum."""
    if isinstance(value, dict):
        return {key: child.upper() if key == "type" and isinstance(child, str) else gemini_schema(child)
                for key, child in value.items()}
    if isinstance(value, list):
        return [gemini_schema(child) for child in value]
    return value


class GeminiJudge(Model):
    def __init__(self, key):
        super().__init__(url=GEMINI, model="gemini-3.5-flash", key=key, prices=RATES["gemini-3.5-flash"])
        self.client.headers.pop("Authorization", None)
        self.client.headers["x-goog-api-key"] = key

    def call(self, prompt, limit=4096, schema=None):
        config = {"temperature": 0, "maxOutputTokens": limit}
        if schema is not None:
            config.update(responseMimeType="application/json", responseSchema=gemini_schema(schema))
        payload = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": config}
        return self._request(f"models/{self.model}:generateContent", payload, prompt, limit)

    def _read_response(self, result):
        candidates = result.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        answer = "".join(part.get("text", "") for part in parts if not part.get("thought"))
        usage = result.get("usageMetadata", {})
        used_input = usage.get("promptTokenCount")
        used_output = usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0) if usage else None
        return answer, used_input, used_output


def official_models(run_path):
    names = ("GEMINI_API_KEY", "OPENROUTER_API_KEY")
    missing = [name for name in names if not os.getenv(name, "").strip()]
    if missing:
        raise ValueError(f"Official TIDE council requires private credentials: {', '.join(missing)}")
    ledger = SpendLedger(run_path / "provider_spend.json", float(os.getenv("MAX_RUN_BUDGET_USD", "0")))
    gemini, router = (os.environ[name].strip() for name in names)
    # Upstream uses native structured Gemini and plain prompt-in/text-out on OpenRouter.
    judges = [GeminiJudge(gemini)] + [
        Model(url=ROUTER, model=name, key=router, prices=RATES[name], structured=False)
        for name in ("anthropic/claude-opus-4.6", "openai/gpt-5.1")
    ]
    answer_model = Model(url=ROUTER, model="openai/gpt-5.2", key=router,
                         prices=RATES["openai/gpt-5.2"], structured=False)
    for model in [answer_model, *judges]:
        model.spend = ledger
    return answer_model, judges
