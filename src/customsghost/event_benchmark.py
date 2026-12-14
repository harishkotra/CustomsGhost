"""Run matched event-ordering prompts against one cached retrieval per question."""
import argparse
import fcntl
import os
import re
from pathlib import Path

from .benchmark import delta, utc
from .corpus import load_tasks, public_question
from .event_order import EVENT_POLICIES, answer_events
from .generation import Model
from .report import export
from .retrieval import Retrieval, query_for
from .scoring import evidence_score, score
from .settings import DATA, RUNS, digest, read_json, write_json
from .split import selection

TASK = "event_sorting"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--split", choices=("dev", "heldout"), required=True)
    parser.add_argument("--per-task", type=int, required=True)
    parser.add_argument("--exclude-cases", type=Path)
    parser.add_argument("--policies", nargs="+", choices=EVENT_POLICIES, default=("direct", "timeline", "pairwise"))
    parser.add_argument("--reuse-evidence", help="Read cached public retrieval traces from an earlier matched run")
    args = parser.parse_args()
    if not re.fullmatch("[a-z][a-z0-9-]{1,80}", args.run) or args.per_task < 1:
        parser.error("Use a simple run name and a positive question limit")
    if len(set(args.policies)) != len(args.policies):
        parser.error("Choose each policy once")
    path = RUNS / args.run
    path.mkdir(parents=True, exist_ok=True)
    with (path / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(path, args)


def run(path, args):
    excluded = read_json(args.exclude_cases) if args.exclude_cases else []
    items = list(selection(args.split, (TASK,), args.per_task, excluded=excluded))
    records = load_tasks()[TASK]
    reuse = None
    if args.reuse_evidence:
        if not re.fullmatch("[a-z][a-z0-9-]{1,80}", args.reuse_evidence):
            raise ValueError("Provide a simple source run name")
        reuse = RUNS / args.reuse_evidence
        prior = read_json(reuse / "run_manifest.json")
        if (prior["split"] != args.split or set(prior["case_ids"]) != {f"{t}:{i}" for t, i in items}
                or prior["retrieval_system"] != "temporal_graph_v2" or prior["max_evidence_tokens"] != 576
                or prior["compact_evidence_headers"] != (os.getenv("TIDE_COMPACT_EVIDENCE") == "1")):
            raise ValueError("Cached traces do not match the requested cohort and evidence settings")
    model = Model()
    if model.key or model.url != "http://127.0.0.1:3111/v1":
        raise ValueError("This experiment uses the local matched model endpoint")
    manifest = {
        "name": args.run, "split": args.split, "tasks": [TASK], "systems": list(args.policies),
        "case_ids": [f"{task}:{i}" for task, i in items], "excluded_case_ids": sorted(set(excluded)),
        "model": model.model, "model_artifact_sha256": os.getenv("LLM_ARTIFACT_SHA256"),
        "provider": model.url, "temperature": 0, "max_output_tokens": 192, "max_evidence_tokens": 576, "top_k": 10,
        "compact_evidence_headers": os.getenv("TIDE_COMPACT_EVIDENCE") == "1",
        "answer_schema_requested": os.getenv("LLM_JSON_SCHEMA", "1") == "1",
        "compact_deterministic_json": os.getenv("TIDE_COMPACT_JSON") == "1",
        "answer_scoring": "upstream exact event order and pairwise accuracy", "judges": [],
        "local_pair_max_output_tokens": 32 if "pairwise_local" in args.policies else None,
        "retrieval_system": "temporal_graph_v2", "evidence_source_run": args.reuse_evidence, "corpus": read_json(DATA / "corpus_manifest.json"),
        "graph": read_json(DATA / "graph_manifest.json"), "vector": read_json(DATA / "vectors/manifest.json"),
        "split_sha256": digest(DATA / "split.json"), "code_revision": os.getenv("CUSTOMSGHOST_CODE_REVISION"),
        "source_hashes": {p.name: digest(p) for p in sorted(Path(__file__).parent.glob("*.py")) if p.name != "api.py"},
    }
    manifest_path = path / "run_manifest.json"
    if manifest_path.exists():
        recorded = read_json(manifest_path)
        if {k: v for k, v in recorded.items() if k not in ("created_at", "completed_at")} != manifest:
            raise ValueError("Run configuration changed; choose a new run name")
        manifest = recorded
    else:
        manifest["created_at"] = utc()
        write_json(manifest_path, manifest)
    cases = path / "cases"
    traces = path / "evidence"
    cases.mkdir(exist_ok=True)
    traces.mkdir(exist_ok=True)
    pending = sum(not (cases / f"{task}-{index:04}-{policy}.json").exists()
                  for task, index in items for policy in args.policies)
    print(f"{args.run}: {len(items)} questions × {len(args.policies)} policies; {pending} pending", flush=True)
    if not pending:
        model.client.close()
        return export(path, manifest)
    engine = None if reuse else Retrieval()
    try:
        for task, index in items:
            record = records[index]
            public = public_question(record)
            cache = traces / f"{index:04}.json"
            if not cache.exists():
                trace = (read_json(reuse / "evidence" / cache.name) if reuse else
                         engine.run("temporal_graph_v2", query_for(task, public), budget=576, top_k=10,
                                    events=public["events_shuffled"]))
                write_json(cache, trace)
            trace = read_json(cache)
            for policy in args.policies:
                target = cases / f"{task}-{index:04}-{policy}.json"
                if target.exists():
                    continue
                before = model.counters()
                row = {
                    "case_id": f"{task}:{index}", "task": task, "system": policy,
                    "thread_id": record["thread_id"], "question": public, "trace": trace,
                    "latency_ms": trace["latency_ms"], "context_tokens": trace["context_tokens"],
                    "score_expected": True, "score": None, "answer": None, "scoring": {},
                    "prompt_tokens": None, "evidence_sha256": digest(cache), **evidence_score(record, trace),
                }
                try:
                    raw, decoded, diagnostics, ms = answer_events(
                        model, policy, public, trace, manifest["max_output_tokens"],
                    )
                    value, scores = score(task, record, decoded)
                    scores["identity_order"] = scores.get("parsed") == list(range(len(public["events_shuffled"])))
                    if policy == "anchored":
                        provisional, details = score(task, record, raw)
                        scores.update(provisional_exact=provisional,
                                      provisional_pairwise_accuracy=details.get("pairwise_accuracy"))
                    row.update(answer=decoded, raw_answer=raw, score=value, scoring={**scores, **diagnostics},
                               status="ok" if value is not None else "unscored", generation_ms=ms)
                except (RuntimeError, ValueError) as exc:
                    row.update(status="failed", error=str(exc))
                row["generation"] = delta(before, model.counters())
                row["prompt_tokens"] = row["generation"]["prompt_tokens"]
                write_json(target, row)
                print(f"{row['case_id']} {policy}: score={row['score']} evidence={row['gold_evidence_recall']}", flush=True)
            export(path, manifest)
    finally:
        if engine:
            engine.close()
        model.client.close()
    manifest["completed_at"] = utc()
    write_json(manifest_path, manifest)
    return export(path, manifest)


if __name__ == "__main__":
    main()
