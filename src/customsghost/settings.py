import hashlib
import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
DATA = Path(os.getenv("CUSTOMSGHOST_DATA", "data"))
RUNS = Path(os.getenv("CUSTOMSGHOST_RUNS", "results/runs"))
TIDE = "5b54d67949571f1aaa6e88c7ee4f496ebd17378f"
SELFGRAPH = "1f57df63f6f69d7388754f42d68a7a4a29744171"
E5_REV = "761b726dd34fb83930e26aab4e9ac3899aa1fa78"
QWEN_REV = "91cad51170dc346986eccefdc2dd33a9da36ead9"
TASKS = (
    "temporal_mcq", "event_sorting", "perturbation_detection",
    "scenario_short_answer", "temporal_scenario_short_answer",
    "relative_time_qa", "open_ended", "context_misalignment",
)
ORIGINAL_SYSTEMS = ("vector", "temporal_vector", "graph", "temporal_graph")
SYSTEMS = (*ORIGINAL_SYSTEMS, "temporal_vector_v2", "temporal_graph_v2")


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))
