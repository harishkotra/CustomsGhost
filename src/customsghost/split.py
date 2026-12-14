"""Group whole benchmark threads before any tuning. Metadata stays in evaluation."""
import hashlib
import random
from collections import Counter, defaultdict

from .corpus import load_tasks
from .settings import DATA, TASKS, TIDE, digest, read_json, write_json


def freeze(seed=42, fraction=0.2):
    tasks = load_tasks()
    groups = defaultdict(Counter)
    for task, rows in tasks.items():
        for row in rows:
            groups[row["thread_id"]][task] += 1
    group_ids = sorted(groups)
    size = round(fraction * len(group_ids))
    totals = {task: len(rows) for task, rows in tasks.items()}
    rng = random.Random(seed)
    best_error = float("inf")
    chosen = set()
    for _ in range(3000):
        candidate = set(rng.sample(group_ids, size))
        counts = sum((groups[key] for key in candidate), Counter())
        error = sum((counts[task] / totals[task] - fraction) ** 2 for task in TASKS)
        if error < best_error:
            chosen, best_error = candidate, error
    counts = Counter()
    partition = {"dev": [], "heldout": []}
    for task, rows in tasks.items():
        for index, row in enumerate(rows):
            split = "dev" if row["thread_id"] in chosen else "heldout"
            partition[split].append(f"{task}:{index}")
            counts[f"{split}/{task}"] += 1
    output = {
        "tide_commit": TIDE, "seed": seed, "dev_fraction": fraction,
        "method": "whole threads; best stratification of 3000 seeded samples by squared task-fraction deviation",
        "qa_sha256": {task: digest(DATA / "upstream/qa" / f"{task}.json") for task in TASKS},
        "counts": dict(counts), "dev_threads": sorted(chosen), "partitions": partition,
    }
    path = DATA / "split.json"
    if path.exists() and read_json(path) != output:
        raise ValueError("A different partition is already frozen")
    write_json(path, output)
    return output


def selection(split, tasks, n_per_task=None, seed=42, excluded=()):
    frozen = read_json(DATA / "split.json")
    if frozen["tide_commit"] != TIDE or any(
        sha != digest(DATA / "upstream/qa" / f"{task}.json") for task, sha in frozen["qa_sha256"].items()
    ):
        raise ValueError("QA files differ from the frozen partition")
    excluded = set(excluded)
    by_task = defaultdict(list)
    partitions = frozen["partitions"]
    cases = partitions["dev"] + partitions["heldout"] if split == "release" else partitions[split]
    for case in cases:
        task, index = case.split(":")
        if task in tasks and case not in excluded:
            by_task[task].append((task, int(index)))
    for task in tasks:
        candidates = by_task[task]
        if n_per_task is not None:
            candidates = sorted(candidates, key=lambda pair: hashlib.sha256(
                f"{seed}:{pair[0]}:{pair[1]}".encode()
            ).digest())[:n_per_task]
        yield from candidates
