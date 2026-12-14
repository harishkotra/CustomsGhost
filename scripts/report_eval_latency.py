"""Regenerate the measured retrieval-plus-generation latency table."""

import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

import numpy as np

run = Path(sys.argv[1])
latencies = defaultdict(list)
spend = defaultdict(float)
for line in (run / "predictions.jsonl").read_text().splitlines():
    row = json.loads(line)
    system = row["system"]
    spend[system] += row.get("generation", {}).get("estimated_usd", 0)
    if row.get("generation_ms") is not None:
        latencies[system].append((row["latency_ms"] + row["generation_ms"]) / 1000)

lines = [
    "# Measured latency and model API spend",
    "",
    "Per-question latency sums timed retrieval and generation, including generation retries. "
    "The run used a fixed serial arm order, so prefix-cache reuse can affect comparisons.",
    "",
    "| System | Answers timed | Mean (s) | Median (s) | P95 (s) | Model API cost per timed question |",
    "|---|---:|---:|---:|---:|---:|",
]
for system, seconds in sorted(latencies.items()):
    lines.append(f"| {system} | {len(seconds)} | {mean(seconds):.2f} | {median(seconds):.2f} | "
                 f"{np.percentile(seconds, 95):.2f} | ${spend[system] / len(seconds):.4f} |")
(run / "latency.md").write_text("\n".join(lines) + "\n")
