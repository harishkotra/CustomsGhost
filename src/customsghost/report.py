import csv
import json
import random
from collections import defaultdict
from statistics import mean

import numpy as np

from .settings import DATA, read_json, write_json


def jsonl(path, rows):
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    temporary.replace(path)


def _number(values):
    numeric = [value for value in values if value is not None]
    return mean(numeric) if numeric else None


def _latencies(rows, field):
    values = [row[field] for row in rows if row.get(field) is not None]
    return {"p50": float(np.percentile(values, 50)), "p95": float(np.percentile(values, 95))} if values else None


def scored_value(row):
    if row["score"] is not None:
        return row["score"]
    if row["score_expected"] and row["status"] in {"failed", "judge_failed"}:
        return 0.0
    return None


def summarize(rows):
    vals = [scored_value(row) for row in rows]
    event_pairs = [row.get("scoring", {}).get("pairwise_accuracy", 0.0) for row in rows
                   if row["task"] == "event_sorting" and scored_value(row) is not None]
    return {
        "processed": len(rows), "answered": sum(row.get("answer") is not None for row in rows),
        "evaluated": sum(row["score"] is not None for row in rows),
        "answer_score_coverage": sum(row["score"] is not None for row in rows) / len(rows) if rows else 0,
        "answer_accuracy": _number(vals),
        "mean_event_pairwise_accuracy": _number(event_pairs), "failures": sum(row["status"] in {"failed", "judge_failed"} for row in rows),
        "format_failures": sum(bool(row.get("scoring", {}).get("format_failure")) for row in rows),
        "evidence_cases": sum(row.get("gold_evidence_recall") is not None for row in rows),
        "evidence_recall": _number(row.get("gold_evidence_recall") for row in rows),
        "correct_source_hit": _number(row.get("gold_evidence_hit") for row in rows),
        "mean_context_tokens": _number(row.get("context_tokens") for row in rows),
        "retrieval_ms": _latencies(rows, "latency_ms"),
        "generation_ms": _latencies(rows, "generation_ms"),
        "answer_api_calls": sum(row.get("generation", {}).get("calls", 0) for row in rows),
        "answer_estimated_usd": sum(row.get("generation", {}).get("estimated_usd", 0) for row in rows),
        "judge_api_calls": sum(row.get("judging", {}).get("calls", 0) for row in rows),
        "judge_estimated_usd": sum(row.get("judging", {}).get("estimated_usd", 0) for row in rows),
        "explanation_score_on_scored_cases": _number(row.get("scoring", {}).get("explanation_score") for row in rows),
    }


def paired(rows, left, right, field, repeats=1000):
    by_id = defaultdict(dict)
    for row in rows:
        if row["system"] in (left, right):
            if field == "answer_accuracy":
                value = scored_value(row)
            elif field == "event_pairwise_accuracy":
                value = row.get("scoring", {}).get("pairwise_accuracy", 0.0) if (
                    row["task"] == "event_sorting" and scored_value(row) is not None
                ) else None
            else:
                value = row.get("gold_evidence_recall")
            if value is not None:
                by_id[row["case_id"]][row["system"]] = (value, row["task"], row["thread_id"])
    paired_rows = [(group[left], group[right]) for group in by_id.values() if left in group and right in group]
    if not paired_rows:
        return None

    def means(items):
        by_task = defaultdict(list)
        for (aval, task, _), (bval, _, _) in items:
            by_task[task].append((aval, bval))
        return tuple(mean(mean(p[i] for p in vals) for vals in by_task.values()) for i in (0, 1))

    own, base = means(paired_rows)
    groups = defaultdict(list)
    for item in paired_rows:
        groups[item[0][2]].append(item)
    rng = random.Random(42)
    blocks = list(groups.values())
    intervals = []
    if len(blocks) > 1:
        for _ in range(repeats):
            a, b = means([item for block in rng.choices(blocks, k=len(blocks)) for item in block])
            intervals.append(100 * (a - b))
    return {
        "system": left, "reference": right, "metric": field, "n_paired": len(paired_rows),
        "n_thread_groups": len(groups), "system_macro": own, "reference_macro": base,
        "absolute_pp": 100 * (own - base), "relative_pct": 100 * (own - base) / base if base else None,
        "ci95_low_pp": float(np.percentile(intervals, 2.5)) if intervals else None,
        "ci95_high_pp": float(np.percentile(intervals, 97.5)) if intervals else None,
        "system_win": sum(a[0] > b[0] for a, b in paired_rows),
        "reference_win": sum(a[0] < b[0] for a, b in paired_rows),
    }


def _csv(path, rows, keys):
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def export(run_dir, manifest):
    rows = [read_json(path) for path in sorted((run_dir / "cases").glob("*.json"))]
    stripped = [{key: value for key, value in row.items() if key != "trace"} for row in rows]
    jsonl(run_dir / "predictions.jsonl", stripped)
    jsonl(run_dir / "retrieval_traces.jsonl", (
        {**row["trace"], "case_id": row["case_id"], "system": row["system"],
         "retrieval_system": row["trace"]["system"]}
        for row in rows if row.get("trace") is not None
    ))
    jsonl(run_dir / "failures.jsonl", (
        row for row in stripped if row["status"] in {"failed", "judge_failed"} or row["scoring"].get("format_failure")
    ))
    task_rows, systems = [], {}
    for system in manifest["systems"]:
        system_rows = [row for row in stripped if row["system"] == system]
        breakdown = {}
        for task in manifest["tasks"]:
            selected = [row for row in system_rows if row["task"] == task]
            breakdown[task] = summarize(selected)
            task_rows.append({"system": system, "task": task, **breakdown[task]})
        summary = summarize(system_rows)
        summary["micro_accuracy"] = summary["answer_accuracy"]
        summary["macro_accuracy"] = _number(item["answer_accuracy"] for item in breakdown.values())
        summary["macro_evidence_recall"] = _number(item["evidence_recall"] for item in breakdown.values())
        summary["exact_event_order_accuracy"] = breakdown.get("event_sorting", {}).get("answer_accuracy")
        systems[system] = {**summary, "tasks": breakdown}
    comparisons = [
        result for left, right in (
            ("temporal_vector", "vector"), ("graph", "vector"),
            ("temporal_graph", "vector"), ("temporal_graph", "temporal_vector"), ("temporal_graph", "graph"),
            ("temporal_vector_v2", "vector"), ("temporal_graph_v2", "vector"),
            ("temporal_graph_v2", "temporal_graph"), ("temporal_graph_v2", "temporal_vector_v2"),
            ("timeline", "direct"), ("pairwise", "direct"), ("pairwise_binary", "direct"), ("anchored", "direct"), ("pairwise_local", "direct"),
        )
        for field in (("answer_accuracy", "event_pairwise_accuracy") if manifest.get("retrieval_system")
                      else ("answer_accuracy", "evidence_recall"))
        if (result := paired(stripped, left, right, field)) is not None
    ]
    _csv(run_dir / "task_breakdown.csv", task_rows,
         ("system", "task", "processed", "answered", "evaluated", "answer_accuracy", "mean_event_pairwise_accuracy", "failures",
          "format_failures", "evidence_cases", "evidence_recall", "correct_source_hit",
          "mean_context_tokens", "retrieval_ms", "generation_ms", "answer_estimated_usd", "judge_estimated_usd"))
    _csv(run_dir / "paired_comparison.csv", comparisons,
         ("system", "reference", "metric", "n_paired", "n_thread_groups", "system_macro", "reference_macro",
          "absolute_pp", "relative_pct", "ci95_low_pp", "ci95_high_pp", "system_win", "reference_win"))
    total = len(manifest["case_ids"]) * len(manifest["systems"])
    local_council = bool(manifest.get("local_ollama_model_digests") and manifest["judges"])
    council_failures = sum(
        row["status"] in {"failed", "judge_failed"} or
        bool(row.get("scoring", {}).get("explanation_scoring", {}).get("judge_error"))
        for row in stripped
    ) if manifest.get("official_council_providers") or local_council else 0
    result = {"status": "complete" if len(rows) == total and not council_failures else "incomplete",
              "official_council_unresolved_pairs": 0 if local_council else council_failures, "processed": len(rows),
              "planned": total, "split": manifest["split"], "systems": systems, "paired": comparisons}
    if local_council:
        result["local_council_unresolved_pairs"] = council_failures
    if manifest.get("official_council_providers") and manifest["split"] == "release":
        heldout = set(read_json(DATA / "split.json")["partitions"]["heldout"])
        output = {}
        for label, subset in (("release", stripped), ("original_heldout", [r for r in stripped if r["case_id"] in heldout])):
            breakdown = {}
            for system in manifest["systems"]:
                rows_for_system = [r for r in subset if r["system"] == system]
                by_task = [summarize([r for r in rows_for_system if r["task"] == task])["answer_accuracy"]
                           for task in manifest["tasks"]]
                breakdown[system] = {"macro_strict_accuracy": _number(by_task),
                                     "evaluated": sum(r["score"] is not None for r in rows_for_system),
                                     "attempted": len(rows_for_system)}
            output[label] = breakdown
        result["official_council_cohorts"] = output
    write_json(run_dir / "metrics.json", result)
    lines = [
        "# CustomsGhost benchmark report", "",
        f"Run `{run_dir.name}` · {manifest['split']} · {len(rows)}/{total} planned system–case pairs processed.",
        "", f"Scope includes {len(manifest['case_ids'])} questions across {len(manifest['tasks'])} selected tasks.",
        f"Generation model: {manifest['model'] or 'none (retrieval diagnostic)'}",
        f"Judge models: {', '.join(manifest['judges']) or 'none'}",
        f"Answer scoring: {manifest.get('answer_scoring', 'see run manifest')}.", "",
        "Accuracy combines only supported answer metrics. Perturbation uses verdict accuracy. "
        "Event sorting uses exact order. Free-form grading is unavailable without the council. "
        "Evidence recall measures clause IDs in supplied evidence and uses annotated provenance only at scoring.",
        "", "| System | Macro answer | Micro answer | Scored | Macro evidence recall | Retrieval p50/p95 (ms) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    pct = lambda value: "—" if value is None else f"{100 * value:.2f}%"
    for name, item in systems.items():
        latency = item["retrieval_ms"]
        latency_label = f"{latency['p50']:.0f}/{latency['p95']:.0f}" if latency else "—"
        lines.append(f"| {name} | {pct(item['macro_accuracy'])} | {pct(item['micro_accuracy'])} | "
                     f"{item['evaluated']}/{item['processed']} | {pct(item['macro_evidence_recall'])} | {latency_label} |")
    lines.extend(["", "| System | Task | Scored | Accuracy | Evidence recall | Failures |",
                  "|---|---|---:|---:|---:|---:|"])
    for row in task_rows:
        lines.append(f"| {row['system']} | {row['task']} | {row['evaluated']}/{row['processed']} | "
                     f"{pct(row['answer_accuracy'])} | {pct(row['evidence_recall'])} | {row['failures']} |")
    lines.extend(["", "| Comparison | Metric | Paired cases | Absolute difference | 95% thread bootstrap CI |",
                  "|---|---|---:|---:|---:|"])
    for row in comparisons:
        interval = "—" if row["ci95_low_pp"] is None else f"[{row['ci95_low_pp']:+.2f}, {row['ci95_high_pp']:+.2f}] pp"
        lines.append(f"| {row['system']} vs {row['reference']} | {row['metric']} | {row['n_paired']} | "
                     f"{row['absolute_pp']:+.2f} pp | {interval} |")
    if "official_council_cohorts" in result:
        lines.extend(["", "## Previously frozen held-out partition", "",
                      "| System | Strict macro accuracy | Scored / attempted |", "|---|---:|---:|"])
        for name, item in result["official_council_cohorts"]["original_heldout"].items():
            lines.append(f"| {name} | {pct(item['macro_strict_accuracy'])} | {item['evaluated']}/{item['attempted']} |")
    lines.extend(["", "See `run_manifest.json`, `metrics.json`, and `task_breakdown.csv` for configuration, "
                  "latencies, costs and coverage. Published TIDE leaderboard comparability requires the full protocol.", ""])
    temporary = run_dir / "report.tmp"
    temporary.write_text("\n".join(lines), encoding="utf-8")
    temporary.replace(run_dir / "benchmark_report.md")
    return result
