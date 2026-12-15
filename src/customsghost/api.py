"""FastAPI interface for the evidence workspace and saved experiments."""
import asyncio
import json
import os
import re
import threading
from contextlib import asynccontextmanager
from datetime import date as CalendarDate
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .corpus import load_tasks, public_question
from .event_order import EVENT_POLICIES, answer_events
from .generation import Model, investigation_prompt, task_prompt
from .retrieval import Retrieval, query_for
from .settings import DATA, RUNS, SYSTEMS, TASKS, read_json

WEB = Path(__file__).parent / "web"
engine = None
guard = threading.Lock()


def generation_available():
    url = os.getenv("LLM_BASE_URL", "").rstrip("/")
    return bool(url and os.getenv("LLM_MODEL")
                and (url != "https://api.openai.com/v1" or os.getenv("LLM_API_KEY")))


class LunaModel(Model):
    def _request(self, route, payload, prompt, limit):
        payload.pop("temperature", None)
        payload["max_completion_tokens"] = payload.pop("max_tokens")
        payload["reasoning_effort"] = "none"
        payload["store"] = False
        return super()._request(route, payload, prompt, limit)


@asynccontextmanager
async def lifespan(_app):
    yield
    if engine is not None:
        await asyncio.to_thread(engine.close)


app = FastAPI(title="CustomsGhost", lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=WEB), name="assets")


class Investigation(BaseModel):
    question: str = Field(default="", max_length=3000)
    date: CalendarDate | None = None
    case_id: str | None = Field(default=None, max_length=80)
    systems: list[str] = Field(default_factory=lambda: ["vector", "temporal_graph_v2"], min_length=1, max_length=4)
    generate: bool = True


@lru_cache(maxsize=1)
def qa():
    return load_tasks()


def run_path(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", name):
        raise HTTPException(404, "Unknown run")
    path = RUNS / name
    if not (path / "run_manifest.json").is_file():
        raise HTTPException(404, "Unknown run")
    return path


def public_case(value):
    if not re.fullmatch(r"[a-z_]+:\d+", value):
        raise HTTPException(404, "Unknown case")
    task, index = value.split(":")
    if task not in TASKS or int(index) >= len(qa()[task]):
        raise HTTPException(404, "Unknown case")
    return task, public_question(qa()[task][int(index)])


def prepared_engine():
    global engine
    if engine is None:
        try:
            if os.getenv("CUSTOMSGHOST_HYDRADB_URI"):
                from .backends.hydradb import open_retrieval

                engine = open_retrieval()
            else:
                engine = Retrieval()
        except (OSError, ValueError) as exc:
            raise HTTPException(503, f"Index unavailable ({type(exc).__name__})") from exc
    return engine


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB / "index.html")


@app.get("/download", include_in_schema=False)
def download_bundle():
    bundle = os.getenv("CUSTOMSGHOST_BUNDLE")
    if not bundle or not Path(bundle).is_file():
        raise HTTPException(404, "No download is configured for this instance")
    return FileResponse(bundle, filename="CustomsGhost.zip", media_type="application/zip")


@app.get("/api/status")
def status():
    hydradb = bool(os.getenv("CUSTOMSGHOST_HYDRADB_URI"))
    graph_path = DATA / "graph_manifest.json"
    graph_scope = "full corpus"
    if hydradb:
        from .backends.hydradb import SCOPES, manifest_path

        scope = os.getenv("CUSTOMSGHOST_HYDRADB_SCOPE", "demo")
        graph_path = manifest_path(scope)
        graph_scope = SCOPES[scope]
    return {
        "corpus": read_json(DATA / "corpus_manifest.json") if (DATA / "corpus_manifest.json").exists() else None,
        "graph_ready": graph_path.exists(),
        "graph_backend": "HydraDBStore" if hydradb else "SQLiteStore",
        "graph_scope": graph_scope,
        "vectors_ready": (DATA / "vectors/manifest.json").exists(),
        "generation_configured": generation_available(),
        "download_available": bool(os.getenv("CUSTOMSGHOST_BUNDLE") and Path(os.environ["CUSTOMSGHOST_BUNDLE"]).is_file()),
    }


@app.get("/api/runs")
def runs():
    rows = []
    for path in RUNS.glob("*/run_manifest.json"):
        manifest = read_json(path)
        metrics_path = path.parent / "metrics.json"
        metrics = read_json(metrics_path) if metrics_path.exists() else {}
        rows.append({
            "name": path.parent.name, "split": manifest["split"], "model": manifest["model"],
            "created_at": manifest["created_at"], "status": metrics.get("status", "incomplete"),
            "processed": metrics.get("processed", 0),
            "planned": len(manifest["case_ids"]) * len(manifest["systems"]),
        })
    return sorted(rows, key=lambda row: row["created_at"], reverse=True)


def case_rows(root):
    path = root / "predictions.jsonl"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


@app.get("/api/runs/{name}")
def run(name: str):
    root = run_path(name)
    manifest = read_json(root / "run_manifest.json")
    summary = read_json(root / "metrics.json") if (root / "metrics.json").exists() else None
    cases = {}
    for row in case_rows(root):
        entry = cases.setdefault(row["case_id"], {"id": row["case_id"], "task": row["task"],
                                                  "question": row["question"]["question"], "scores": {}})
        entry["scores"][row["system"]] = {"score": row["score"], "status": row["status"]}
    return {"manifest": manifest, "metrics": summary, "cases": list(cases.values())}


@app.get("/api/runs/{name}/case/{case_id}")
def stored_case(name: str, case_id: str):
    root = run_path(name)
    task, public = public_case(case_id)
    index = int(case_id.rsplit(":", 1)[-1])
    manifest = read_json(root / "run_manifest.json")
    records = []
    for system in manifest["systems"]:
        if system not in (*SYSTEMS, *EVENT_POLICIES):
            continue
        path = root / "cases" / f"{task}-{index:04}-{system}.json"
        if path.is_file():
            row = read_json(path)
            records.append({
                key: row.get(key) for key in
                ("system", "answer", "score", "status", "trace", "generation_ms", "gold_evidence_recall")
            })
    if not records:
        raise HTTPException(404, "The case has no saved predictions or retrieval traces")
    return {"id": case_id, "task": task, "question": public, "results": records}


@app.get("/api/questions")
def questions():
    if not (DATA / "split.json").is_file():
        return []
    ids = read_json(DATA / "split.json")["partitions"]["dev"]
    seen, rows = set(), []
    for identifier in ids:
        task = identifier.split(":")[0]
        if task in seen:
            continue
        seen.add(task)
        _, row = public_case(identifier)
        rows.append({"id": identifier, "task": task, **row})
    return rows


@app.post("/api/investigate")
def investigate(request: Investigation):
    if len(set(request.systems)) != len(request.systems) or any(system not in SYSTEMS for system in request.systems):
        raise HTTPException(422, "Provide unique, supported retrieval systems")
    if request.case_id:
        task, question = public_case(request.case_id)
        query = query_for(task, question)
    elif request.question.strip():
        task, question, query = None, {"question": request.question}, request.question
    else:
        raise HTTPException(422, "Enter a question or select a benchmark case")
    as_of = request.date.isoformat() if request.date else None
    with guard:
        retriever = prepared_engine()
        results = [
            {"system": system, "trace": retriever.run(system, query, as_of=as_of,
                                                     events=question.get("events_shuffled") if task == "event_sorting" else None,
                                                     options=question.get("options", ()))}
            for system in request.systems
        ]
    model = None
    if request.generate and generation_available():
        try:
            if (os.getenv("LLM_BASE_URL", "").rstrip("/") == "https://api.openai.com/v1"
                    and os.getenv("LLM_MODEL") == "gpt-6-luna"):
                model = LunaModel(trust_env=False)
            else:
                model = Model()
        except ValueError:
            pass
    try:
        for item in results:
            item.update(answer=None, generation_ms=None, status="retrieval only")
            if model and item["trace"]["evidence"]:
                try:
                    if task == "event_sorting":
                        policy = os.getenv("EVENT_ORDER_POLICY", "direct")
                        if policy not in EVENT_POLICIES:
                            raise ValueError("Invalid EVENT_ORDER_POLICY")
                        _, answer, _, latency = answer_events(model, policy, question, item["trace"], 192)
                    else:
                        if task:
                            prompt, schema = task_prompt(task, question, item["trace"])
                        else:
                            prompt, schema = investigation_prompt(query, item["trace"], as_of), None
                        answer, latency = model.call(prompt, 192, schema)
                    item.update(answer=answer, generation_ms=latency, status="answer generated")
                except (RuntimeError, ValueError):
                    item["status"] = "generation unavailable"
            elif request.generate:
                item["status"] = "generation unavailable" if not model else "insufficient evidence"
    finally:
        if model:
            model.client.close()
    return {"task": task, "question": question, "results": results}
