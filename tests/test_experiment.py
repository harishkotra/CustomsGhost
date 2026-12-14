import pytest

from customsghost.report import paired, summarize
from customsghost.retrieval import evidence_block, fit_evidence, token_count
from customsghost.scoring import evidence_score, score
from customsghost.settings import DATA


@pytest.mark.skipif(not (DATA / "models/qwen-tokenizer.json").exists(), reason="make download for tokenizer")
def test_budget_and_evidence_offsets():
    source = {"title": "T", "id": "x", "section": "2", "document": "D", "clause_id": "src",
              "effective_date": None, "publication_date": None, "ocr_identifier_date": None, "archive_date": None,
              "text": "সংশোধিত regulation " * 900}
    evidence = fit_evidence([{"source": source, "score": 1.0}], "regulation", 170, 1)
    assert token_count(evidence_block(evidence)) <= 170
    item, = evidence
    start, end = item["text_offsets"]
    assert item["text"] == source["text"][start:end]
    assert evidence_score({"clause_text_ids": ["src", "other"]}, {"evidence": evidence})["gold_evidence_recall"] == .5


@pytest.mark.skipif(not (DATA / "upstream/scorers").exists(), reason="make download for upstream scorers")
def test_upstream_parsers():
    assert score("temporal_mcq", {"options": ["A", "B"], "answer_index": 1}, '{"choice_index":1}')[0] == 1
    assert score("perturbation_detection", {"is_perturbed": False}, '{"verdict":"CORRECT"}')[0] == 1
    data = {"events_shuffled": ["later event", "earlier event"],
            "answer_ordered": [{"event": "earlier event", "date": "2000-01-01"},
                               {"event": "later event", "date": "2010-01-01"}]}
    assert score("event_sorting", data, '{"ordered_indices":[1,0]}')[0] == 1
    assert score("event_sorting", data, '{"ordered_indices":[1,1]}')[0] == 0


def test_metrics_count_failures_and_pair_threads():
    row = {"case_id": "x", "task": "event_sorting", "thread_id": "r", "score_expected": True}
    rows = [{**row, "system": "vector", "score": None, "status": "failed"},
            {**row, "system": "temporal_graph", "score": 1.0, "status": "ok"}]
    assert summarize(rows)["answer_accuracy"] == .5
    assert paired(rows, "temporal_graph", "vector", "answer_accuracy")["absolute_pp"] == 100
