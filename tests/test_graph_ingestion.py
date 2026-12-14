from customsghost import graph


def test_ingestion_resume_keeps_source_and_relation_ids(tmp_path, monkeypatch):
    row = {
        "id": "example-source", "title": "Example notification", "section": "clause_1",
        "source_file": "fixture.json", "document": "fixture", "instrument": "sro:128/2017",
        "effective_date": None, "text": "Notification S.R.O. 135-AIN/2012 is hereby repealed.",
    }
    inputs = tmp_path / "corpus.jsonl"
    inputs.write_text(row["text"], encoding="utf-8")
    monkeypatch.setattr(graph, "CORPUS_FILE", inputs)
    monkeypatch.setattr(graph, "GRAPH", tmp_path / "graph.sqlite")
    monkeypatch.setattr(graph, "GRAPH_META", tmp_path / "graph_manifest.json")
    monkeypatch.setattr(graph, "INGEST_STATE", tmp_path / "checkpoint.sqlite")
    monkeypatch.setattr(graph, "load_corpus", lambda: [row])

    first = graph.build_graph()
    second = graph.build_graph()
    assert first["insertion_occurrences"] == second["insertion_occurrences"]
    identity = graph.entity_id("instrumentidentifier", "sro:135/2012")
    with graph.open_graph() as sdk:
        result = sdk.retrieve(entity_ids=[identity], depth=1, budget_tokens=500)
        repeal, = [item for item in result.subgraph.relations if item.type == "REPEALS"]
        assert repeal.revision == 1
        assert repeal.properties["source_id"] == row["id"]
        assert repeal.properties["quote"] == row["text"]
        assert repeal.source_count == 1
        assert any(record.kind == "passage" for record in result.context_records)
