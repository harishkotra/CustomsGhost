"""Run the actual embedded SDK across a close and reopen."""
from pathlib import Path
from tempfile import TemporaryDirectory

from selfgraph import SQLiteStore, SyncSelfGraph

SCHEMA = {
    "entities": [
        {"name": "Provision", "synonyms": ["regulation"]},
        {"name": "Version"},
    ],
    "relations": [
        {"type": "HAS_LEGAL_VERSION", "from": {"types": ["Provision"], "max_count": 1},
         "to": {"types": ["Version"]}},
    ],
}

with TemporaryDirectory() as directory:
    path = str(Path(directory) / "smoke.sqlite")
    options = {"schema": SCHEMA, "contradiction": "supersede"}
    with SyncSelfGraph(store=SQLiteStore(path), **options) as graph:
        for name, year in [("First tariff", 2020), ("Second tariff", 2022)]:
            result = graph.insert.text(
                f"Example rate schedule: {name}.", source_id=f"example:{year}",
                event_time=f"{year}-01-01",
                facts={
                    "entities": [
                        {"type": "Provision", "name": "Synthetic tariff", "aliases": ["Example duty"]},
                        {"type": "Version", "name": name},
                    ],
                    "relations": [
                        {"from_entity": "provision:synthetic-tariff", "type": "HAS_LEGAL_VERSION",
                         "to_entity": f"version:{name.lower().replace(' ', '-')}",
                         "evidence": [{"quote": f"Example rate schedule: {name}."}]},
                    ],
                },
            )
            assert result.relations and result.source_version
    with SyncSelfGraph(store=SQLiteStore(path), **options) as graph:
        for year, expected in [(2021, "version:first-tariff"), (2023, "version:second-tariff")]:
            result = graph.retrieve("Example duty regulation", as_of=f"{year}-01-01")
            print(year, [r.to_entity for r in result.subgraph.relations], result.context[:400])
            assert {r.to_entity for r in result.subgraph.relations} == {expected}
            assert any(record.kind == "passage" for record in result.context_records)
        alias = graph.entities.find("Example duty")
        assert any(e.entity.id == "provision:synthetic-tariff" for e in alias)
        answerability = graph.check_answerable("Example duty regulation")
        print("Answerability:", answerability.model_dump_json())
