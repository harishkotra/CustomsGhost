import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from .settings import DATA, TASKS, TIDE, digest, read_json, write_json
from .temporal import date_mentions, effective_date, instruments

BASE_URL = f"https://raw.githubusercontent.com/icsetepa44/TIDE/{TIDE}/"
GITHUB = f"https://github.com/icsetepa44/TIDE/blob/{TIDE}/"
RAG = "RAG evaluation pipeline/"
SOURCE_FILE = DATA / "upstream/simplified_corpus.json"
CORPUS_FILE = DATA / "corpus.jsonl"
SOURCE_KEYS = {
    "store_id", "type", "source_file", "text_id", "clause_number", "clause_title",
    "merged_clause_number", "resolved_text", "merged_metadata_number",
    "metadata_category", "metadata_title",
}
PUBLIC_FIELDS = {
    "question", "scenario", "options", "events_shuffled", "statement", "misaligned_context",
}


def source_url(path):
    # The vector snapshot contains this OCR file from the extraction mirror.
    tree = "Entity and Concept Extraction" if path.startswith(
        "customs_sros_OCR/20240606_203-AIN_2024_55_Customs/"
    ) else "Document Parsing"
    return GITHUB + quote(f"{tree}/Custom_Data/Data/" + path, safe="/")


def normalize(input_path=SOURCE_FILE):
    rows = read_json(input_path)
    indexed = defaultdict(list)
    ids = set()
    for row in rows:
        if (not isinstance(row, dict) or set(row) - SOURCE_KEYS or row.get("type") not in {"clause", "metadata"}
                or not row.get("store_id") or not row.get("source_file") or not isinstance(row.get("resolved_text"), str)):
            raise ValueError("Expected only pinned TIDE simplified regulatory source records")
        if row["store_id"] in ids:
            raise ValueError(f"Duplicate source id {row['store_id']}")
        ids.add(row["store_id"])
        indexed[row["source_file"]].append(row)
    for path, group in indexed.items():
        name = Path(path).parent.name
        doc_kind = path.split("/", 1)[0].removeprefix("customs_").removesuffix("_OCR")
        identity = instruments(name) if doc_kind == "sros" else []
        if doc_kind == "sros" and not identity:
            for header in group[:5]:
                caption = header.get("clause_title") or header.get("metadata_title") or ""
                first_line = header["resolved_text"].split("\n", 1)[0][:160]
                # Only explicit SRO headings count as an instrument's own identifier.
                for heading in (caption, first_line):
                    if not re.match(r"^\s*(?:S\s*\.?\s*R\s*\.?\s*O|এস[.,\s]*আর[.,\s]*ও)", heading, re.I):
                        continue
                    identified = instruments(heading)
                    if identified:
                        identity = identified[:1]
                        break
                if identity:
                    break
        filename = re.match(r"((?:19|20)\d{6})(?:_|$)", name)
        archived = date_mentions(filename[1], compact=True) if filename else []
        # The date encoded by TIDE in its OCR clause identifiers can differ from archive date.
        label_dates = Counter()
        for row in group:
            suffix = re.search(r"_(.+)_clause_\d+$", (row.get("text_id") or "").removeprefix(name))
            if suffix:
                values = {x[2] for x in date_mentions(suffix[1])}
                if len(values) == 1:
                    label_dates.update(values)
        document_date = label_dates.most_common(1)
        # OCR consolidations mix compilation and issuance. Record the identifier date with its own semantics.
        issued = None
        for header in group[:3]:
            if header["type"] != "metadata":
                continue
            for line in header["resolved_text"].splitlines()[:12]:
                if re.search(r"^\s*(?:dated|date\s*[:,-]|তারিখ\s*[:,-])", line, re.I):
                    dates = {item[2] for item in date_mentions(line)}
                    if len(dates) == 1:
                        issued = dates.pop().isoformat()
                        break
            if issued:
                break
        for row in group:
            text = row["resolved_text"]
            lang = bool(re.search("[\u0980-\u09ff]", text))
            english = bool(re.search(r"[A-Za-z]{3,}", text))
            published = None
            header = "\n".join(text.splitlines()[:6])
            if row["type"] == "metadata" and re.search(r"published (?:in the|on)|গেজেটে প্রকাশিত", header, re.I):
                dates = {item[2] for item in date_mentions(header)}
                if len(dates) == 1:
                    published = dates.pop().isoformat()
            yield {
                "id": row["store_id"], "clause_id": row.get("text_id"),
                "section": row.get("clause_number") or row.get("metadata_category"),
                "merged_clause_id": row.get("merged_clause_number"),
                "title": row.get("clause_title") or row.get("metadata_title") or "",
                "kind": row["type"], "instrument_type": doc_kind, "instrument": identity[0] if identity else None,
                "document": name, "source_file": path, "source_url": source_url(path),
                "ocr_identifier_date": document_date[0][0].isoformat() if document_date else None,
                "archive_date": archived[0][2].isoformat() if archived else None,
                "publication_date": published, "issuance_date": issued,
                "effective_date": effective_date(text), "end_date": None,
                "language": "bn/en" if lang and english else "bn" if lang else "en" if english else "und",
                "text": text,
            }


def prepare_sources():
    rows = list(normalize())
    CORPUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = CORPUS_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
    temporary.replace(CORPUS_FILE)
    manifest = {
        "upstream": TIDE, "input_sha256": digest(SOURCE_FILE), "corpus_sha256": digest(CORPUS_FILE),
        "documents": len({row["source_file"] for row in rows}), "records": len(rows),
        "record_types": dict(Counter(row["kind"] for row in rows)),
        "languages": dict(Counter(row["language"] for row in rows)),
        "explicit_effective_dates": sum(bool(row["effective_date"]) for row in rows),
        "archive_dated_records": sum(bool(row["archive_date"]) for row in rows),
        "empty_records": sum(not bool(row["text"].strip()) for row in rows),
        "characters": sum(len(row["text"]) for row in rows),
    }
    write_json(DATA / "corpus_manifest.json", manifest)
    return manifest


def load_corpus():
    with CORPUS_FILE.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def public_question(record):
    return {key: value for key, value in record.items() if key in PUBLIC_FIELDS}


def load_tasks():
    return {task: read_json(DATA / "upstream/qa" / f"{task}.json")["qa_pairs"] for task in TASKS}
