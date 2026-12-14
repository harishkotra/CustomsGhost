import json

import pytest

from customsghost.corpus import CORPUS_FILE, load_corpus, load_tasks, normalize, public_question
from customsghost.settings import DATA, read_json
from customsghost.split import selection


def source(prose):
    return {
        "store_id": "clause-x", "type": "clause", "text_id": "source-x",
        "source_file": "customs_sros_OCR/20170601_128-AIN_/doc_output.json",
        "clause_number": "clause_1", "clause_title": "এস.আর.ও. নং ১২৮-আইন/২০১৭",
        "resolved_text": prose,
    }


def test_source_language_and_header(tmp_path):
    path = tmp_path / "source.json"
    text = "এস.আর.ও. নং ১২৮-আইন/২০১৭\n| পণ্য | Duty |\n| দ্রব্য | 5% |"
    path.write_text(json.dumps([source(text)], ensure_ascii=False))
    record, = normalize(path)
    assert record["text"] == text
    assert record["id"] == "clause-x"
    assert record["instrument"] == "sro:128/2017"
    assert record["archive_date"] == "2017-06-01"
    assert record["effective_date"] is None
    assert record["publication_date"] is None
    assert record["language"] == "bn/en"


def test_ingestion_rejects_evaluation_fields_and_duplicates(tmp_path):
    path = tmp_path / "source.json"
    data = source("text")
    for records in [[{**data, "answer": "gold"}], [data, data]]:
        path.write_text(json.dumps(records))
        with pytest.raises(ValueError):
            list(normalize(path))


@pytest.mark.skipif(not CORPUS_FILE.exists(), reason="make prepare to load real TIDE")
def test_real_source_and_thread_split():
    sources = load_corpus()
    assert len(sources) == 4940 and len({s["id"] for s in sources}) == 4940
    assert any("|" in row["text"] and row["language"] == "bn/en" for row in sources)
    split = read_json(DATA / "split.json")
    a, b = (set(split["partitions"][name]) for name in ("dev", "heldout"))
    assert len(a | b) == 3050 and not a & b
    tasks = load_tasks()
    def threads(cases):
        return {tasks[task][int(index)]["thread_id"] for task, index in (case.split(":") for case in cases)}
    assert not threads(a) & threads(b)
    selected = list(selection("dev", ("temporal_mcq",), 3))
    assert selected == list(selection("dev", ("temporal_mcq",), 3))
    public = public_question(tasks["temporal_mcq"][0])
    assert set(public) == {"question", "options"}


def test_sdk_persistence_and_history():
    import subprocess
    import sys
    result = subprocess.run([sys.executable, "scripts/smoke.py"],
                            capture_output=True, text=True, timeout=45, check=True)
    assert "2021 ['version:first-tariff']" in result.stdout
    assert "2023 ['version:second-tariff']" in result.stdout
