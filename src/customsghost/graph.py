"""Build and read a provenance-carrying graph using the persistent SelfGraph SDK."""
import hashlib
import json
import re
import sqlite3
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

from selfgraph import SQLiteStore, SyncSelfGraph

from .corpus import CORPUS_FILE, load_corpus
from .settings import DATA, SELFGRAPH, digest, read_json, write_json
from .temporal import DIGITS, instrument_mentions

GRAPH = DATA / "regulations.sqlite"
GRAPH_META = DATA / "graph_manifest.json"
INGEST_STATE = DATA / "graph_checkpoint.sqlite"
SCHEMA = {
    "entities": [
        {"name": "RegulatoryInstrument", "synonyms": ["statutory notification", "SRO", "গেজেট"]},
        {"name": "SourcePassage", "synonyms": ["clause", "provision", "বিধি"]},
        {"name": "InstrumentIdentifier", "synonyms": ["notification number", "এস.আর.ও"]},
        {"name": "HSCode", "synonyms": ["tariff heading", "classification", "এইচ.এস"]},
    ],
    "relations": [
        {"type": "CONTAINS_PASSAGE", "from": {"types": ["RegulatoryInstrument"]}, "to": {"types": ["SourcePassage"]}},
        {"type": "NAMES_INSTRUMENT", "from": {"types": ["RegulatoryInstrument"]}, "to": {"types": ["InstrumentIdentifier"]}},
        *({"type": kind, "from": {"types": ["SourcePassage"]}, "to": {"types": ["InstrumentIdentifier"]}}
          for kind in ("REFERENCES", "AMENDS", "REPEALS", "REPLACES")),
        {"type": "CITES_HS_CODE", "from": {"types": ["SourcePassage"]}, "to": {"types": ["HSCode"]}},
    ],
}
AMEND = re.compile(r"\bamend(?:ed|ment|ments)?\b|সংশোধন|সংশোধিত", re.I)
REPEAL = re.compile(r"\b(?:is|are|hereby)\s+(?:hereby\s+)?(?:repealed|rescinded)\b|রহিত (?:করিয়া|করিয়া|করিল|করা হইল|হইল)|বাতিল (?:করিয়া|করিয়া|করিল|করা হইল)", re.I)
REPLACE = re.compile(r"\bsubstitut(?:ed|ion)\b|\breplaced\b|প্রতিস্থাপ", re.I)
SUBSCOPE = re.compile(r"\b(?:section|clause|schedule|table|paragraph|entry|rule)\s+(?:no\.?\s*)?(?:[০-৯0-9]+|[IVX]+)\b|দফা|অনুচ্ছেদ|তফসিল|সারণি|টেবিল|টেবলে|উপবিধি|ধারা|এর\s*বিধি", re.I)
WHOLE_REPEAL = re.compile(
    r"(?:notification|S\s*\.?\s*R\s*\.?\s*O\s*\.?).{0,165}\b(?:is|are)\s+(?:hereby\s+)?(?:repealed|rescinded)\b|"
    r"(?:প্রজ্ঞাপনটি|প্রজ্ঞাপন)\s*(?:এতদ্দ্বারা\s*)?(?:রহিত|বাতিল)\s*(?:করিল|করা হইল|হইল)", re.I
)
HS = re.compile(r"\b(?:H\.?\s*S\.?\s*(?:codes?|headings?)|এইচ\.?\s*এস\.?\s*কোড)\s*[:–-]?\s*(\d{2,4}\.\d{2}(?:\.\d{2,4})?)", re.I)


def entity_id(kind, value):
    return kind + ":" + hashlib.sha256(value.encode()).hexdigest()[:24]


def identifier_entity(value):
    number, year = value.removeprefix("sro:").split("/")
    return {"id": entity_id("instrumentidentifier", value), "type": "InstrumentIdentifier",
            "name": f"SRO {number}/{year}", "aliases": [f"{number}-AIN/{year}", f"{number}-আইন/{year}"],
            "properties": {"instrument": value}}


def extract_references(text, own_id):
    # One unique referenced instrument per sentence is required to attach a change cue.
    # OCR full stops are often part of S.R.O., so split only at hard line/section boundaries.
    seen = set()
    for line in re.split(r"[।\n]+|(?<=[a-z)])\.\s+(?=[A-Z][a-z])", text):
        references = instrument_mentions(line)
        distinct = {value for _, _, value in references if own_id != value}
        for start, end, target in references:
            if target == own_id:
                continue
            quote = line.strip()
            if len(quote) > 640:
                quote = line[max(0, start - 200):end + 350].strip()
            relation, scope = "REFERENCES", "reference only"
            if len(distinct) == 1:
                if REPEAL.search(quote):
                    relation = "REPEALS"
                    scope = "instrument" if WHOLE_REPEAL.search(quote) and not SUBSCOPE.search(quote) else "unresolved or partial"
                elif REPLACE.search(quote):
                    relation, scope = "REPLACES", "partial or unresolved"
                elif AMEND.search(quote):
                    relation, scope = "AMENDS", "partial or unresolved"
            if (target, relation) not in seen:
                seen.add((target, relation))
                yield relation, target, scope, quote


def facts_for(row, known_instruments):
    pid = entity_id("sourcepassage", row["id"])
    did = entity_id("regulatoryinstrument", row["source_file"])
    identities = row["instrument"] or ""
    name = row["title"] or row["section"] or row["id"]
    passage = {"id": pid, "type": "SourcePassage", "name": name[:240],
               "properties": {"source_id": row["id"], "excerpt": row["text"][:1600],
                              "instrument": identities}}
    doc = {"id": did, "type": "RegulatoryInstrument", "name": row["document"][:240],
           "properties": {"instrument": identities, "source_file": row["source_file"]}}
    entities = {pid: passage, did: doc}
    relations = [{
        "from_entity": did, "type": "CONTAINS_PASSAGE", "to_entity": pid,
        "properties": {"source_id": row["id"]},
        "evidence": [{"quote": row["text"][:180]}],
    }]
    if identities:
        identity = identifier_entity(identities)
        entities[identity["id"]] = identity
        relations.append({"from_entity": did, "type": "NAMES_INSTRUMENT",
                          "to_entity": identity["id"], "properties": {"source_id": row["id"]}})
    for rel, target, scope, quote in extract_references(row["text"], identities):
        identifier = identifier_entity(target)
        entities[identifier["id"]] = identifier
        properties = {"source_id": row["id"], "target": target, "scope": scope,
                      "target_in_corpus": target in known_instruments, "quote": quote}
        # Source-level commencement must not be inherited as the legal date of
        # a different printed clause. An explicit date in this passage can be used.
        event_time = row["effective_date"] if rel != "REFERENCES" else None
        relations.append({"from_entity": pid, "type": rel, "to_entity": identifier["id"],
                          "properties": properties, "event_time": event_time, "evidence": [{"quote": quote}]})
    for match in list(HS.finditer(row["text"].translate(DIGITS)))[:6]:
        code = match[1]
        cid = entity_id("hscode", code)
        entities[cid] = {"id": cid, "type": "HSCode", "name": f"HS code {code}"}
        quote = row["text"][match.start():match.end()]
        relations.append({"from_entity": pid, "type": "CITES_HS_CODE", "to_entity": cid,
                          "properties": {"source_id": row["id"], "quote": quote},
                          "evidence": [{"quote": quote}]})
    return {"entities": list(entities.values()), "relations": relations}


def open_graph():
    return SyncSelfGraph(store=SQLiteStore(str(GRAPH)), schema=SCHEMA, level="light",
                         resolver="exact", seeds="synonyms")


def build_graph(limit=None):
    started = time.monotonic()
    rows = load_corpus()
    selected = rows if limit is None else rows[:limit]
    known = {row["instrument"] for row in rows if row["instrument"]}
    signature = digest(CORPUS_FILE) + ":" + digest(Path(__file__))
    if not GRAPH.exists() and INGEST_STATE.exists():
        raise ValueError("Graph missing while checkpoint exists. Rebuild both together.")
    with closing(sqlite3.connect(INGEST_STATE)) as state, open_graph() as graph:
        state.execute("PRAGMA journal_mode=WAL")
        state.execute("CREATE TABLE IF NOT EXISTS settings (signature TEXT PRIMARY KEY)")
        state.execute("CREATE TABLE IF NOT EXISTS completed (id TEXT PRIMARY KEY, relations TEXT NOT NULL)")
        existing = state.execute("SELECT signature FROM settings").fetchone()
        if existing and existing[0] != signature:
            raise ValueError("Graph inputs or extractor changed. Rebuild into an empty directory or remove both graph and checkpoint.")
        state.execute("INSERT OR IGNORE INTO settings VALUES (?)", (signature,))
        state.commit()
        counters = Counter()
        completed = dict(state.execute("SELECT id, relations FROM completed"))
        for offset, row in enumerate(selected):
            if row["id"] in completed:
                counters.update(json.loads(completed[row["id"]]))
                continue
            facts = facts_for(row, known)
            graph.insert.text(row["text"], source_id=row["id"], facts=facts, redact=False,
                              metadata={"source_file": row["source_file"], "id": row["id"]})
            count = Counter(rel["type"] for rel in facts["relations"])
            count["passages"] = 1
            count["unresolved_reference_occurrences"] = sum(
                rel["properties"].get("target_in_corpus") is False for rel in facts["relations"]
            )
            state.execute("INSERT INTO completed VALUES (?,?)", (row["id"], json.dumps(count)))
            state.commit()
            counters.update(count)
            if offset % 200 == 0:
                print(f"SelfGraph index {offset}/{len(selected)}", flush=True)
        full = len(selected) == len(rows)
        manifest = {
            "sdk_commit": SELFGRAPH, "backend": "SQLiteStore", "corpus_sha256": digest(CORPUS_FILE),
            "extractor_signature": signature, "covered_records": len(selected), "full_corpus": full,
            "insertion_occurrences": dict(counters), "seconds_this_invocation": round(time.monotonic() - started, 2),
            "api_calls": 0, "api_cost_usd": 0,
        }
        if full or not GRAPH_META.exists() or not read_json(GRAPH_META)["full_corpus"]:
            write_json(GRAPH_META, manifest)
        return manifest


def require_graph():
    manifest = read_json(GRAPH_META)
    if not manifest["full_corpus"] or manifest["corpus_sha256"] != digest(CORPUS_FILE):
        raise ValueError("A current full-corpus graph index is required")
