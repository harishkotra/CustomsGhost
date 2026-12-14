import json

from customsghost.event_order import decode_event_order, event_pairs, order_prompt


def test_pairwise_order_combines_choices_across_alternating_orientation():
    gold = [2, 0, 1, 3]
    pairs = event_pairs(len(gold))
    votes = [min(pair, key=gold.index) for pair in pairs]
    raw, details = decode_event_order("pairwise", json.dumps({"earlier_event": votes}), len(gold))
    assert json.loads(raw)["ordered_indices"] == gold
    assert details["agreement"] == details["valid_votes"] == len(pairs)


def test_unresolved_pairs_do_not_create_inferred_votes():
    pairs = event_pairs(3)
    raw, details = decode_event_order("pairwise", json.dumps({"earlier_event": [None] * len(pairs)}), 3)
    assert json.loads(raw)["ordered_indices"] == [0, 1, 2]
    assert details["valid_votes"] == 0
    assert decode_event_order("pairwise", '{"earlier_event":[0]}', 3)[0] == ""


def test_timeline_prompt_includes_public_events_and_requires_order():
    prompt, schema = order_prompt("timeline", {"question": "Sort.", "events_shuffled": [
        "A rule was amended", "A rule was introduced",
    ]}, {"evidence": []})
    assert "Event 0: A rule was amended" in prompt
    assert "Event 1: A rule was introduced" in prompt
    assert list(schema["properties"]) == ["timeline_note", "ordered_indices"]
    assert schema["properties"]["ordered_indices"]["minItems"] == 2


def test_anchor_uses_typed_dates_and_preserves_unresolved_slots():
    raw = '{"supporting_document":[1,2,3],"ordered_indices":[0,1,2]}'
    docs = [
        {"source": {"issuance_date": "2024-04-01"}},
        {"source": {"archive_date": "2010-01-01"}},
        {"source": {"issuance_date": "2025-01-01", "effective_date": "2023-10-01"}},
    ]
    answer, audit = decode_event_order("anchored", raw, 3, events=[
        "The first notification is issued", "The rules were amended", "The exemption takes effect",
    ], evidence=docs)
    assert json.loads(answer)["ordered_indices"] == [2, 1, 0]
    assert audit["anchored_dates"] == {0: "2024-04-01", 2: "2023-10-01"}


def test_binary_pairwise_votes_are_side_choices():
    correct = [1, 2, 0]
    votes = ["A" if correct.index(a) < correct.index(b) else "B" for a, b in event_pairs(3)]
    raw, audit = decode_event_order("pairwise_binary", json.dumps({"earlier_side": votes}), 3)
    assert json.loads(raw)["ordered_indices"] == correct
    assert audit["valid_votes"] == 3


def test_independent_pairs_reuse_the_same_evidence_prefix():
    from customsghost.event_order import answer_events

    class Stub:
        def __init__(self):
            self.calls = []

        def call(self, prompt, limit, schema):
            self.calls.append((prompt, limit, schema))
            return '{"earlier":"?"}', 2.0

    m = Stub()
    _, _, diagnostic, latency = answer_events(
        m, "pairwise_local", {"events_shuffled": ["One", "Two", "Three"]}, {"evidence": []}, 192,
    )
    assert len(m.calls) == 3
    assert all(limit == 32 for _, limit, _ in m.calls)
    assert len({prompt.split("Compare two events")[0] for prompt, _, _ in m.calls}) == 1
    assert latency == 6.0
    assert diagnostic["valid_votes"] == 0


def test_policy_export_keeps_arm_and_retriever_identity(tmp_path):
    import json

    from customsghost.report import export
    from customsghost.settings import write_json

    cases = tmp_path / "cases"
    case = {
        "case_id": "event_sorting:1", "task": "event_sorting", "thread_id": "t",
        "system": "anchored", "score": 1.0, "score_expected": True, "status": "ok",
        "scoring": {"pairwise_accuracy": 1.0},
        "trace": {"system": "temporal_graph_v2", "evidence": []},
    }
    write_json(cases / "event_sorting-0001-anchored.json", case)
    export(tmp_path, {"tasks": ["event_sorting"], "systems": ["anchored"], "case_ids": [case["case_id"]],
                      "split": "dev", "model": "test", "judges": [], "retrieval_system": "temporal_graph_v2"})
    trace = json.loads((tmp_path / "retrieval_traces.jsonl").read_text())
    assert trace["case_id"] == case["case_id"]
    assert trace["system"] == "anchored"
    assert trace["retrieval_system"] == "temporal_graph_v2"
