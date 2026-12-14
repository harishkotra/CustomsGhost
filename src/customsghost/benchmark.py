"""Resumable matched experiment runner. Gold metadata stays in evaluation."""
import fcntl
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from .corpus import load_tasks, public_question
from .generation import Model, local_ollama_models, task_prompt, upstream
from .official_council import official_models
from .report import export
from .retrieval import REVISED_SYSTEMS, Retrieval, query_for, token_count
from .scoring import DETERMINISTIC, evidence_score, score, strict_tide_score
from .settings import DATA, RUNS, SELFGRAPH, TIDE, digest, read_json, write_json
from .split import selection


def utc():
    return datetime.now(timezone.utc).isoformat()


def delta(before, after):
    return {key: after[key] - before[key] for key in after}


def aggregate_counters(models):
    summed = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "estimated_usd": 0}
    for model in models:
        for key, value in model.counters().items():
            summed[key] += value
    return summed


def case_complete(path, retry_failures):
    if not path.exists():
        return False
    if not retry_failures:
        return True
    item = read_json(path)
    explanation = item.get("scoring", {}).get("explanation_scoring", {})
    return item["status"] not in ("failed", "judge_failed") and not explanation.get("judge_error")


def run_experiment(args):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", args.run):
        raise ValueError("Use a simple run name")
    run_path = RUNS / args.run
    run_path.mkdir(parents=True, exist_ok=True)
    with (run_path / "run.lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            return _run(args, run_path)
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _run(args, run_path):
    tasks, systems = tuple(args.tasks), tuple(args.systems)
    dataset = load_tasks()
    excluded = read_json(args.exclude_cases) if args.exclude_cases else []
    if not isinstance(excluded, list) or any(not isinstance(case, str) for case in excluded):
        raise ValueError("Exclusions must be a JSON list of case IDs")
    items = list(selection(args.split, tasks, args.per_task, excluded=excluded))
    output_tokens = args.output_tokens
    local_digests = {}
    if args.local_ollama and os.getenv("EMBEDDING_BASE_URL"):
        raise ValueError("Clear EMBEDDING_BASE_URL to use local E5 embeddings")
    if args.official_council:
        if args.retrieval_only or os.getenv("TIDE_COMPACT_JSON", "0") == "1":
            raise ValueError("Official council requires answer generation with the standard TIDE prompts")
        model, judges = official_models(run_path)
    elif args.local_ollama and not args.retrieval_only:
        model, judges, local_digests = local_ollama_models(args.council)
    else:
        judges = [Model(f"EVAL_JUDGE_{i}") for i in range(1, 4)] if args.council else []
        model = None if args.retrieval_only else Model()
    if len({judge.model for judge in judges}) != len(judges):
        raise ValueError("Supply three distinct council judge models")
    if args.retrieval_only and judges:
        raise ValueError("Council grading requires answer generation")
    strict = args.official_council or (args.local_ollama and bool(judges))
    use_vectors = any("vector" in system or system in REVISED_SYSTEMS for system in systems)
    use_graph = any("graph" in system for system in systems)
    folder = Path(__file__).parent
    manifest = {
        "name": args.run, "split": args.split, "tasks": list(tasks), "systems": list(systems),
        "case_ids": [f"{task}:{i}" for task, i in items], "per_task_cap": args.per_task,
        "excluded_case_ids": sorted(set(excluded)),
        "qa_sha256": read_json(DATA / "split.json")["qa_sha256"],
        "corpus": read_json(DATA / "corpus_manifest.json"), "split_sha256": digest(DATA / "split.json"),
        "selfgraph_commit": SELFGRAPH, "tide_commit": TIDE,
        "graph": read_json(DATA / "graph_manifest.json") if use_graph else None,
        "vector": read_json(DATA / "vectors/manifest.json") if use_vectors else None,
        "source_hashes": {path.name: digest(path) for path in sorted(folder.glob("*.py")) if path.name not in {"api.py"}},
        "code_revision": os.getenv("CUSTOMSGHOST_CODE_REVISION"),
        "model": model.model if model else None, "provider": model.url if model else None,
        "model_artifact_sha256": os.getenv("LLM_ARTIFACT_SHA256"),
        "judges": [judge.model for judge in judges], "judge_providers": [judge.url for judge in judges],
        "temperature": 0, "official_council_providers": args.official_council, "max_output_tokens": output_tokens, "max_evidence_tokens": args.budget,
        "context_tokenizer_sha256": digest(DATA / "models/qwen-tokenizer.json"),
        "compact_evidence_headers": os.getenv("TIDE_COMPACT_EVIDENCE") == "1",
        "top_k": args.top_k, "answer_schema_requested": not args.official_council and os.getenv("LLM_JSON_SCHEMA", "1") == "1",
        "routing": "TIDE original query fields and answer templates. Exact event parsing with optional official fallback.",
        "answer_scoring": "retrieval only" if not model else (
            "TIDE strict accuracy; official council/date-gating; partial scores retained"
            if args.official_council else (
                "TIDE strict accuracy; local replacement council/date-gating; partial scores retained"
                if strict else ("upstream deterministic plus council/date-gating" if judges
                                else "upstream deterministic; perturbation verdict only")
            )
        ),
        "compact_deterministic_json": os.getenv("TIDE_COMPACT_JSON", "0") == "1",
        "request_retry_limit": 3, "max_concurrency": 1,
    }
    if args.local_ollama:
        manifest["local_ollama_model_digests"] = local_digests
    path = run_path / "run_manifest.json"
    if path.exists():
        original = read_json(path)
        check = {key: value for key, value in original.items() if key not in {"created_at", "updated_at", "completed_at"}}
        if check != manifest:
            raise ValueError("Run configuration changed. Create a new run name for modified experiments.")
        manifest = original
    else:
        manifest["created_at"] = utc()
        write_json(path, manifest)

    cases_path = run_path / "cases"
    cases_path.mkdir(exist_ok=True)
    pending = sum(not case_complete(cases_path / f"{task}-{index:04}-{system}.json", args.retry_failures)
                  for task, index in items for system in systems)
    planned = len(items) * len(systems)
    print(f"{args.run}: {len(items)} questions × {len(systems)} systems = {planned} pairs; {pending} pending",
          flush=True)
    if not pending:
        return export(run_path, manifest)
    if model and not args.official_council:
        requests = pending * (2 if judges and "perturbation_detection" in tasks else 1)
        input_high = max(
            token_count(task_prompt(task, public_question(dataset[task][i]), {"evidence": []})[0])
            for task, i in items
        ) + args.budget
        paid = model.key or any(judge.key for judge in judges)
        estimate = model.estimate(requests * 3, input_high + 128, output_tokens)
        estimate += sum(judge.estimate(pending * 6, input_high + 3000, 4096) for judge in judges)
        print(f"Provider budget estimate: ${estimate:.4f}, including retries; input measured with Qwen tokenizer",
              flush=True)
        budget = float(os.getenv("MAX_RUN_BUDGET_USD", "0"))
        if paid and (budget <= 0 or estimate > budget or any(
            candidate.key and not (candidate.input_price > 0 and candidate.output_price > 0)
            for candidate in (model, *judges)
        )):
            raise ValueError("Configure provider prices and a sufficient MAX_RUN_BUDGET_USD")
    output_state = run_path / "generation"
    output_state.mkdir(exist_ok=True)
    engine = Retrieval(use_vectors, use_graph)
    try:
        batch = 0
        for task, index in items:
            record = dataset[task][index]
            case_id = f"{task}:{index}"
            public = public_question(record)
            query = query_for(task, public)
            for system in systems:
                target = cases_path / f"{task}-{index:04}-{system}.json"
                if case_complete(target, args.retry_failures):
                    continue
                cache = output_state / target.name
                result = {
                    "case_id": case_id, "task": task, "system": system, "thread_id": record["thread_id"],
                    "question": public, "answer": None, "score": None, "scoring": {}, "trace": None,
                    "score_expected": bool(model and (judges or task in DETERMINISTIC)), "status": "retrieval_only",
                }
                answer_usage = model.counters() if model else {}
                judge_usage = aggregate_counters(judges)
                try:
                    if cache.exists():
                        stored = read_json(cache)
                        trace = stored["trace"]
                    else:
                        trace = engine.run(system, query, budget=args.budget, top_k=args.top_k,
                                           events=public.get("events_shuffled") if task == "event_sorting" else None,
                                           options=public.get("options", ()))
                        stored = {"trace": trace, "answer": None, "explanation": None, "generation_ms": None,
                                  "generation": {}, "generation_attempts": 0}
                        write_json(cache, stored)
                    result.update(trace=trace, latency_ms=trace["latency_ms"], context_tokens=trace["context_tokens"])
                    if model and stored["answer"] is None:
                        prompt, schema = task_prompt(task, public, trace)
                        answer, gen_ms = model.call(prompt, output_tokens, schema)
                        stored.update(answer=answer, generation_ms=gen_ms, generation=delta(answer_usage, model.counters()))
                        write_json(cache, stored)
                    if model:
                        if task == "perturbation_detection" and judges and stored["explanation"] is None and                            upstream()[0].parse_verdict(stored["answer"]) == "INCORRECT":
                            prompt, _ = task_prompt(task, public, trace, explanation=True)
                            before = model.counters()
                            explanation, gen_ms = model.call(prompt, output_tokens)
                            stored.update(explanation=explanation, generation_ms=stored["generation_ms"] + gen_ms)
                            for key, change in delta(before, model.counters()).items():
                                stored["generation"][key] = stored["generation"].get(key, 0) + change
                            write_json(cache, stored)
                        result.update(answer=stored["answer"], explanation=stored["explanation"],
                                      generation_ms=stored["generation_ms"], generation=stored["generation"])
                    result.update(evidence_score(record, trace))
                    if model:
                        value, details = score(task, record, result["answer"], judges, result["explanation"])
                        if strict:
                            value = strict_tide_score(value, details)
                        result.update(score=value, scoring=details, status="ok" if value is not None else (
                            "judge_failed" if details.get("judge_error") else "unscored"
                        ))
                except (RuntimeError, ValueError, OSError, KeyError) as exc:
                    result.update(status="failed", error=f"{type(exc).__name__}: {exc}")
                    if model and not result.get("generation"):
                        result["generation"] = delta(answer_usage, model.counters())
                result["judging"] = delta(judge_usage, aggregate_counters(judges))
                write_json(target, result)
                batch += 1
                print(f"{case_id} {system}: {result['status']}, score={result['score']}, "
                      f"recall={result.get('gold_evidence_recall')}", flush=True)
                if batch % (120 if args.official_council else 12) == 0:
                    export(run_path, manifest)
    finally:
        engine.close()
        if model:
            model.client.close()
        for judge in judges:
            judge.client.close()
        manifest["updated_at"] = utc()
        if len(list(cases_path.glob("*.json"))) == planned:
            manifest["completed_at"] = manifest["updated_at"]
        write_json(path, manifest)
        export(run_path, manifest)
    return read_json(run_path / "metrics.json")
