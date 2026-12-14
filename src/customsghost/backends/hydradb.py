"""Live HydraDB index for the investigation workspace."""

import argparse
import fcntl
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from selfgraph import HydraDBStore, SyncSelfGraph

from ..corpus import CORPUS_FILE, load_corpus
from ..graph import SCHEMA, entity_id, facts_for
from ..retrieval import Retrieval
from ..settings import DATA, digest, read_json, write_json
from .. import graph as extractor

ROOT = DATA / "hydradb"
SCOPES = {"demo": "two-instrument investigation demo", "full": "full corpus"}
DEMO_INSTRUMENTS = {"sro:128/2017", "sro:182/2010"}


def manifest_path(scope):
    return ROOT / ("manifest.json" if scope == "demo" else "full-manifest.json")


def open_index(scope):
    uri = os.environ["CUSTOMSGHOST_HYDRADB_URI"]
    token_path = Path(os.getenv("CUSTOMSGHOST_HYDRADB_TOKEN_FILE", str(ROOT / "auth-token")))
    store = HydraDBStore(uri, auth=token_path.read_text().strip())
    namespace = "default" if scope == "demo" else "customsghost-full"
    return SyncSelfGraph(store=store, namespace=namespace, schema=SCHEMA, level="light",
                         resolver="exact", seeds="synonyms")


def build_index(scope):
    rows = load_corpus()
    known = {row["instrument"] for row in rows if row["instrument"]}
    selected = rows
    if scope == "demo":
        selected = [row for row in rows if row["instrument"] in DEMO_INSTRUMENTS]
        if {row["instrument"] for row in selected} != DEMO_INSTRUMENTS:
            raise ValueError("The corpus is missing a demo instrument")
    manifest = {
        "backend": "HydraDBStore",
        "scope": SCOPES[scope],
        "corpus_sha256": digest(CORPUS_FILE),
        "extractor_sha256": digest(Path(extractor.__file__)),
        "covered_records": len(selected),
        "instruments": sorted(DEMO_INSTRUMENTS) if scope == "demo" else None,
        "uri": os.environ["CUSTOMSGHOST_HYDRADB_URI"],
    }
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / f"{scope}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with closing(sqlite3.connect(ROOT / f"{scope}-checkpoint.sqlite")) as state, open_index(scope) as graph:
            state.execute("CREATE TABLE IF NOT EXISTS completed (signature TEXT, id TEXT, PRIMARY KEY (signature, id))")
            signature = ":".join(manifest[key] for key in ("uri", "corpus_sha256", "extractor_sha256"))
            completed = {row[0] for row in state.execute("SELECT id FROM completed WHERE signature = ?", (signature,))}
            for position, row in enumerate(selected, 1):
                if row["id"] in completed and graph.entities.get(entity_id("sourcepassage", row["id"])):
                    continue
                graph.insert.text(row["text"], source_id=row["id"], facts=facts_for(row, known), redact=False,
                                  metadata={"source_file": row["source_file"], "id": row["id"]})
                state.execute("INSERT OR IGNORE INTO completed VALUES (?, ?)", (signature, row["id"]))
                state.commit()
                if position % 100 == 0:
                    print(f"HydraDB indexed {position}/{len(selected)} passages", flush=True)
        write_json(manifest_path(scope), manifest)
    return manifest


def open_retrieval():
    scope = os.getenv("CUSTOMSGHOST_HYDRADB_SCOPE", "demo")
    manifest = read_json(manifest_path(scope))
    if (manifest["corpus_sha256"] != digest(CORPUS_FILE)
            or manifest["extractor_sha256"] != digest(Path(extractor.__file__))
            or manifest["uri"] != os.environ["CUSTOMSGHOST_HYDRADB_URI"]):
        raise ValueError("Build the HydraDB index for this corpus, extractor and endpoint")
    return HydraDBRetrieval(scope, manifest["instruments"])


class HydraDBRetrieval(Retrieval):
    def __init__(self, scope, instruments):
        super().__init__(use_graph=False)
        self.graph = open_index(scope)
        self.indexed_passages = {
            entity_id("sourcepassage", row["id"])
            for row in self.rows if instruments is None or row["instrument"] in instruments
        }

    def graph_candidates(self, query, identifiers, semantic_ids=()):
        seeds = [seed for seed in semantic_ids if seed in self.indexed_passages]
        return super().graph_candidates(query, identifiers, seeds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", choices=SCOPES, default="demo")
    print(build_index(parser.parse_args().scope))
