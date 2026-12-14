"""Verify the live investigation path without sending any model requests."""

import httpx

from customsghost.settings import DATA, write_json

START_DATE_QUESTION = "When does SRO 182-AIN/2010 take effect under the baggage rules?"
REPEAL_QUESTION = "Which earlier notification does S.R.O. 128-AIN/2017 repeal, and what customs duty concession does it introduce?"


def investigate(client, question, date):
    response = client.post("/api/investigate", json={"question": question, "date": date, "generate": False})
    response.raise_for_status()
    data = response.json()
    trace = next(item["trace"] for item in data["results"] if item["system"] == "temporal_graph_v2")
    return data, trace


with httpx.Client(base_url="http://127.0.0.1:3000", trust_env=False, timeout=30) as client:
    status = client.get("/api/status").raise_for_status().json()
    assert status["graph_backend"] == "HydraDBStore" and status["graph_ready"]
    before, before_trace = investigate(client, START_DATE_QUESTION, "2010-06-30")
    after, after_trace = investigate(client, START_DATE_QUESTION, "2010-07-01")
    repeal, repeal_trace = investigate(client, REPEAL_QUESTION, "2017-07-01")

commencement = next(item["source"] for item in after_trace["evidence"]
                    if item["source"]["effective_date"] == "2010-07-01")
assert any(item["source_id"] == commencement["id"] and item["reason"] == "not yet effective"
           for item in before_trace["excluded"])
assert all(item["source"]["id"] != commencement["id"] for item in before_trace["evidence"])
assert any(edge["type"] == "REPEALS" and edge["target"] == "sro:135/2012" and edge["quote"]
           and edge["target_in_corpus"] is False
           and any(item["source"]["id"] == edge["source_id"] for item in repeal_trace["evidence"])
           for edge in repeal_trace["relationships"])
write_json(DATA / "hydradb" / "demo-traces.json", {
    "backend": status["graph_backend"], "scope": status["graph_scope"],
    "before": before, "after": after, "repeal": repeal,
})
print("HydraDB verified: commencement excluded before July 1, present on July 1; cited repeal edge returned.")
