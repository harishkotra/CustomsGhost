import json

import httpx
import pytest

from customsghost.official_council import GeminiJudge, SpendLedger, SpendLimitReached, official_models
from customsghost.scoring import strict_tide_score


def test_missing_official_credentials_are_reported_names_only(tmp_path, monkeypatch):
    for name in ("GEMINI_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY, OPENROUTER_API_KEY"):
        official_models(tmp_path)


def test_native_gemini_uses_structured_schema_and_bills_thoughts(monkeypatch):
    requests = []

    def handler(request):
        requests.append(json.loads(request.content))
        assert request.url.path.endswith("gemini-3.5-flash:generateContent")
        assert request.headers["x-goog-api-key"] == "mock"
        return httpx.Response(200, json={
            "candidates": [{"content": {"parts": [{"text": "internal", "thought": True}, {"text": "{}"}]}}],
            "usageMetadata": {"promptTokenCount": 7, "candidatesTokenCount": 2, "thoughtsTokenCount": 3},
        })

    judge = GeminiJudge("mock")
    judge.client.close()
    with httpx.Client(transport=httpx.MockTransport(handler), headers={"x-goog-api-key": "mock"}) as client:
        judge.client = client
        result, _ = judge.call("Task", 32, {"type": "object", "properties": {"type": {"type": "boolean"}}})
    assert result == "{}"
    assert requests[0]["generationConfig"]["responseSchema"]["properties"]["type"]["type"] == "BOOLEAN"
    assert judge.counters()["completion_tokens"] == 5


def test_spend_ledger_keeps_reservations_across_resume(tmp_path):
    path = tmp_path / "spend.json"
    ledger = SpendLedger(path, 5)
    ledger.adjust(4)
    ledger.adjust(-1.5, settled=True)
    resumed = SpendLedger(path, 5)
    with pytest.raises(SpendLimitReached):
        resumed.adjust(3)
    assert resumed.amount == 2.5


def test_strict_tide_keeps_partial_rubric_separate():
    details = {}
    assert strict_tide_score(0.5, details) == 0
    assert details["partial_rubric_score"] == 0.5
    assert strict_tide_score(1.0, {}) == 1.0
    assert strict_tide_score(None, {}) is None


def test_release_selection_is_exact_union_of_frozen_partitions():
    from customsghost.settings import TASKS
    from customsghost.split import selection

    release = list(selection("release", TASKS))
    assert len(release) == len(set(release)) == 3050
    assert set(release) == set(selection("dev", TASKS)) | set(selection("heldout", TASKS))
