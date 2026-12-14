"""Matched evidence budgets and four retrieval configurations."""
import os
import re
import time
from datetime import date
from functools import lru_cache

from tokenizers import Tokenizer

from .corpus import load_corpus
from .graph import entity_id, open_graph, require_graph
from .settings import DATA
from .temporal import applicability, instruments, query_date
from .temporal_search import date_strength, date_windows, interleave_rankings

BILINGUAL_TERMS = {
    "baggage": "ব্যাগেজ", "duty": "শুল্ক", "exemption": "অব্যাহতি", "warehouse": "গুদাম",
    "import": "আমদানি", "export": "রপ্তানি", "licence": "লাইসেন্স", "license": "লাইসেন্স",
    "passenger": "যাত্রী", "tariff": "ট্যারিফ", "amendment": "সংশোধন",
    "replacement": "প্রতিস্থাপন", "repeal": "রহিত", "customs": "কাস্টমস",
    "machinery": "যন্ত্রপাতি", "manufacturer": "উৎপাদনকারী", "tax": "কর",
}
QUERY_FIELDS = {
    "scenario_short_answer": ("scenario", "question"),
    "temporal_scenario_short_answer": ("scenario", "question"),
    "event_sorting": ("events_shuffled",),
    "perturbation_detection": ("statement",),
}
REVISED_SYSTEMS = ("temporal_vector_v2", "temporal_graph_v2")
CHANGES = re.compile(r"\b(repeal\w*|amend\w*|replac\w*|sort\w*|chronolog\w*|compared|later|changed)\b", re.I)


def query_for(task, public):
    names = QUERY_FIELDS.get(task, ("question",))
    parts = [public[name] for name in names]
    return "\n".join("\n".join(value) if isinstance(value, list) else value for value in parts)


@lru_cache(maxsize=1)
def context_tokenizer():
    return Tokenizer.from_file(str(DATA / "models/qwen-tokenizer.json"))


def token_count(text):
    return len(context_tokenizer().encode(text, add_special_tokens=False).ids)


def evidence_block(rows):
    if not rows:
        return ""
    parts = ["You are given the following official source document(s). Use them to answer.", ""]
    for rank, item in enumerate(rows, 1):
        p = item["source"]
        dates = " · ".join(f"{label} {p[field]}" for label, field in (
            ("effective", "effective_date"), ("publication", "publication_date"),
            ("OCR identifier date", "ocr_identifier_date"), ("archive date", "archive_date"),
        ) if p[field])
        label = p["title"] or p["section"] or p["document"]
        header = (f"--- DOCUMENT {rank}: {label} ---" if os.getenv("TIDE_COMPACT_EVIDENCE") == "1"
                  else f"--- DOCUMENT {rank}: {p['id']} | {label} | {p['document']} ---")
        parts.extend([header,
                      *([f"Source date metadata: {dates}"] if dates else []), item["text"], ""])
    return "\n".join(parts) + "\n"


def excerpt(text, query, limit):
    tokenizer = context_tokenizer()
    offsets = tokenizer.encode(text, add_special_tokens=False).offsets
    if len(offsets) <= limit:
        return text, 0, len(text)
    # Select an intact contiguous source window. Keep source-relative offsets and flag excerpts.
    terms = {word.casefold() for word in re.findall(r"[^\W_]{3,}", query, re.UNICODE)}
    starts = range(0, len(offsets), max(1, limit // 2))
    best_score, best = -1, (0, 0)
    for start in starts:
        end = min(len(offsets), start + limit)
        start = max(0, end - limit)
        left, right = offsets[start][0], offsets[end - 1][1]
        candidate = text[left:right].casefold()
        score = sum(term in candidate for term in terms)
        if score > best_score:
            best_score, best = score, (left, right)
    left, right = best
    return text[left:right], left, right


def fit_evidence(candidates, query, budget, top_k, segments=1):
    results = []
    per_passage = max(32, budget // min(top_k, max(4, segments + 2 if segments > 1 else 4)))
    for rank, item in enumerate(candidates[:top_k], 1):
        row = item["source"]
        packed = {**item, "source": {key: val for key, val in row.items() if key != "text"},
                  "rank": rank, "text": ""}
        remaining = budget - token_count(evidence_block(results + [packed])) - 4
        if remaining < 16:
            continue
        text, start, end = excerpt(row["text"], item.get("excerpt_query", query), min(per_passage, remaining))
        packed.pop("excerpt_query", None)
        packed.update(text=text, text_offsets=[start, end])
        if token_count(evidence_block(results + [packed])) <= budget:
            results.append(packed)
    return results


def prioritization(row, score, when, ids, comparisons):
    status = applicability(row, when)
    exact = row["instrument"] in ids
    boost = 0.018 if exact else 0.0
    if when and not comparisons:
        if status in {"not yet effective", "explicit validity ended"}:
            boost -= 0.1
        elif row["effective_date"]:
            boost += 0.007
        elif row["archive_date"] and row["archive_date"] > when.isoformat():
            # This is a ranking signal only. Archive date is not a legal cutoff.
            boost -= 0.014
    return score + boost, status


class Retrieval:
    def __init__(self, use_vectors=True, use_graph=True):
        self.rows = load_corpus()
        self.by_id = {row["id"]: row for row in self.rows}
        self.graph = None
        self.vector = None
        if use_graph:
            require_graph()
            self.graph = open_graph()
        if use_vectors:
            from .vector import VectorIndex
            self.vector = VectorIndex(self.rows)

    def close(self):
        if self.graph is not None:
            self.graph.close()

    def graph_candidates(self, query, identifiers, semantic_ids=()):
        expanded = " ".join(BILINGUAL_TERMS[word] for word in sorted(
            set(re.findall(r"[a-z]+", query.lower())) & BILINGUAL_TERMS.keys()
        ))
        enriched = f"{query}\n{expanded}" if expanded else query
        found = self.graph.search(enriched, kinds=["entity"], types=["SourcePassage"], k=24)
        lexical = {hit.id: i for i, hit in enumerate(found.hits)}
        seeds = dict.fromkeys((*semantic_ids, *lexical))
        seeds = {key: idx for idx, key in enumerate(seeds)}
        subgraphs = []
        if seeds:
            native = self.graph.retrieve(entity_ids=list(seeds), strategy="bfs", depth=2, max_nodes=96,
                                         skip_hubs=True, budget_tokens=1000)
            subgraphs.append((native, None))
        for instrument in identifiers[:4]:
            anchor = entity_id("instrumentidentifier", instrument)
            if self.graph.entities.get(anchor):
                traced = self.graph.retrieve(entity_ids=[anchor], strategy="bfs", depth=3,
                                             max_nodes=80, skip_hubs=True, budget_tokens=900)
                subgraphs.append((traced, instrument))
        candidates, relations = {}, {}
        for result, anchor in subgraphs:
            for rel in result.subgraph.relations:
                properties = rel.properties
                if rel.type in {"REFERENCES", "AMENDS", "REPEALS", "REPLACES", "CITES_HS_CODE"}:
                    relations[rel.id] = {
                        "id": rel.id, "type": rel.type, "from": rel.from_entity, "to": rel.to_entity,
                        "event_time": rel.event_time.date().isoformat() if rel.event_time else None,
                        "source_id": properties.get("source_id"), "target": properties.get("target"),
                        "scope": properties.get("scope"), "quote": properties.get("quote"),
                        "target_in_corpus": properties.get("target_in_corpus"),
                    }
            for position, entity in enumerate(result.subgraph.entities):
                source = self.by_id.get(entity.properties.get("source_id"))
                if not source:
                    continue
                if entity.id in seeds:
                    base = 1 / (20 + seeds[entity.id])
                    via = "SelfGraph semantic seed" if entity.id in semantic_ids else "SelfGraph lexical seed"
                elif anchor:
                    base = 1 / (27 + position / 7)
                    via = f"SelfGraph traversal from {anchor}"
                else:
                    base = 1 / (40 + position / 5)
                    via = "SelfGraph traversal from lexical seeds"
                if source["instrument"] in identifiers:
                    base += 0.025
                previous = candidates.get(source["id"])
                if previous is None or base > previous[1]:
                    candidates[source["id"]] = (source, base, via)
        return list(candidates.values()), list(relations.values()), {
            "sdk_seed_count": len(seeds), "sdk_reason": found.reason,
            "instrument_anchors": [anchor for _, anchor in subgraphs if anchor],
            "native_passages": sum(r.kind == "passage" for result, _ in subgraphs for r in result.context_records),
        }

    def revised_candidates(self, system, segments, as_of, options):
        semantic_graph = system == "temporal_graph_v2"
        vectors = self.vector.embedder.embed(segments, query=True)
        rankings, relationships, excluded = [], {}, {}
        seed_count = expansion_count = 0
        used_targets = set()
        option_targets = [date_windows(option) for option in options]
        for segment, query_vector in zip(segments, vectors, strict=True):
            targets = date_windows(segment, as_of)
            if not as_of and option_targets and all(len(windows) == 1 for windows in option_targets):
                targets = tuple(dict.fromkeys((*targets, *(windows[0] for windows in option_targets))))
            used_targets.update(targets)
            identifiers = instruments(segment)
            dense = self.vector.rank(segment, query_vector=query_vector)
            scores = {row["id"]: rank for rank, (row, _) in enumerate(dense)}
            when = date.fromisoformat(as_of) if as_of else None
            if when is None and re.search(r"\bas of\b", segment, re.I):
                when, _ = query_date(segment)
            relevance = {}
            for row, _ in dense:
                exact = row["instrument"] in identifiers
                value = 1 / (20 + scores[row["id"]]) + 0.025 * date_strength(row, targets)
                if exact:
                    value += 0.036 if row["kind"] == "clause" else 0.026
                relevance[row["id"]] = value
            if semantic_graph:
                # Bind the shared multilingual candidates into actual SDK passage nodes,
                # then rank the reachable evidence using both retrieval signals.
                anchored = sorted(dense, key=lambda item: -relevance[item[0]["id"]])[:12]
                anchors = [entity_id("sourcepassage", row["id"]) for row, _ in anchored]
                anchor_sources = {row["id"] for row, _ in anchored}
                pool, edges, diagnostic = self.graph_candidates(segment, identifiers, anchors)
                seed_count += diagnostic["sdk_seed_count"]
                expansion_count += sum(row["id"] not in anchor_sources for row, _, _ in pool)
                relationships.update((edge["id"], edge) for edge in edges)
            else:
                pool = [(row, 0.0, "multilingual semantic search") for row, _ in dense]
            repeals = {}
            if when and semantic_graph:
                for edge in edges:
                    if (edge["type"] == "REPEALS" and edge["scope"] == "instrument" and edge["event_time"]
                            and date.fromisoformat(edge["event_time"]) <= when):
                        repeals[edge["target"]] = edge["id"]
            ranked = []
            for row, graph_score, via in pool:
                status = applicability(row, when)
                if status in {"not yet effective", "explicit validity ended"}:
                    excluded[row["id"]] = {"source_id": row["id"], "reason": status}
                    continue
                if row["instrument"] in repeals:
                    excluded[row["id"]] = {"source_id": row["id"], "reason": "explicit dated instrument repeal",
                                           "relationship_id": repeals[row["instrument"]]}
                    continue
                value = relevance[row["id"]] + 0.22 * graph_score
                ranked.append({"source": row, "score": value, "retrieval_path": via,
                               "applicability": status, "excerpt_query": segment})
            ranked.sort(key=lambda item: -item["score"])
            rankings.append(ranked)
        return list(interleave_rankings(rankings)), list(relationships.values()), list(excluded.values()), {
            "event_queries": len(segments), "sdk_seed_count": seed_count, "sdk_expanded_candidates": expansion_count,
            "date_windows": [[lo.isoformat(), hi.isoformat()] for lo, hi in sorted(used_targets)],
        }

    def run(self, system, query, *, as_of=None, budget=None, top_k=None, query_vector=None, graph_result=None,
            events=None, options=()):
        started = time.perf_counter()
        budget = int(os.getenv("MAX_CONTEXT_TOKENS", "2048")) if budget is None else budget
        top_k = int(os.getenv("RETRIEVAL_TOP_K", "10")) if top_k is None else top_k
        if budget < 1 or top_k < 1:
            raise ValueError("Evidence budget and top-k must be positive")
        when, resolution = query_date(query, as_of)
        identifiers = instruments(query)
        temporal = system in ("temporal_vector", "temporal_graph")
        comparing = bool(CHANGES.search(query)) and not as_of
        relationships, diagnostics = [], {}
        if system in REVISED_SYSTEMS:
            results, relationships, excluded, diagnostics = self.revised_candidates(
                system, events or [query], as_of, options,
            )
            if not as_of and not re.search(r"\bas of\b", query, re.I):
                when = None
                resolution = "evidence date targets" if diagnostics["date_windows"] else "date unresolved"
        else:
            if system in ("vector", "temporal_vector"):
                raw = [(row, score, "cosine similarity" if system == "vector" else "dense and lexical rank fusion")
                       for row, score in self.vector.rank(query, strong=temporal, query_vector=query_vector)]
            elif system in ("graph", "temporal_graph"):
                raw, relationships, diagnostics = graph_result or self.graph_candidates(query, identifiers)
            else:
                raise ValueError(f"Unknown system {system}")
            results = []
            excluded = []
            for row, score, via in raw:
                ranked, status = prioritization(row, score, when, identifiers if system == "temporal_vector" else (), comparing) if temporal else (score, "unchecked")
                if temporal and when and not comparing:
                    if status in {"not yet effective", "explicit validity ended"}:
                        excluded.append({"source_id": row["id"], "reason": status})
                        continue
                    if system == "temporal_graph":
                        repeal = next((r for r in relationships if r["type"] == "REPEALS" and r["scope"] == "instrument"
                                       and r["target"] == row["instrument"] and r["event_time"]
                                       and date.fromisoformat(r["event_time"]) <= when), None)
                        if repeal:
                            excluded.append({"source_id": row["id"], "reason": "explicit dated instrument repeal",
                                             "relationship_id": repeal["id"]})
                            continue
                results.append({"source": row, "score": ranked, "retrieval_path": via, "applicability": status})
            if temporal:
                results.sort(key=lambda item: -item["score"])
        evidence = fit_evidence(results, query, budget, top_k,
                                segments=len(events) if events and system in REVISED_SYSTEMS else 1)
        evidence_ids = {item["source"]["id"] for item in evidence}
        contributing = evidence_ids | {item["source_id"] for item in excluded[:12]}
        return {
            "system": system, "query": query, "as_of": when.isoformat() if when else None, "date_resolution": resolution,
            "evidence": evidence, "context_tokens": token_count(evidence_block(evidence)),
            "relationships": [r for r in relationships if r["source_id"] in contributing],
            "excluded": excluded[:12], "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "answerability": "source evidence available; legal applicability may be unresolved" if evidence else "insufficient evidence",
            "diagnostics": {**diagnostics, "ranked_candidates": len(results), "evidence_top_k": top_k,
                            "identified_instruments": identifiers, "excluded_count": len(excluded),
                            "comparison_query": comparing},
        }
