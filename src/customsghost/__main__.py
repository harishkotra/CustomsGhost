import argparse

from pathlib import Path

from .settings import ORIGINAL_SYSTEMS, SYSTEMS, TASKS


def main():
    parser = argparse.ArgumentParser(prog="customsghost")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("download").add_argument("--model", action="store_true")
    commands.add_parser("prepare")
    commands.add_parser("audit")
    commands.add_parser("index-vector")
    commands.add_parser("index-graph").add_argument("--limit", type=int)
    run = commands.add_parser("benchmark")
    run.add_argument("--run", required=True)
    run.add_argument("--split", choices=("dev", "heldout", "release"), default="dev")
    run.add_argument("--tasks", nargs="+", choices=TASKS, default=TASKS)
    run.add_argument("--systems", nargs="+", choices=SYSTEMS, default=ORIGINAL_SYSTEMS)
    run.add_argument("--per-task", type=int)
    run.add_argument("--exclude-cases", type=Path)
    run.add_argument("--budget", type=int, default=2048)
    run.add_argument("--top-k", type=int, default=10)
    run.add_argument("--output-tokens", type=int, default=192)
    run.add_argument("--retrieval-only", action="store_true")
    run.add_argument("--retry-failures", action="store_true")
    council = run.add_mutually_exclusive_group()
    council.add_argument("--council", action="store_true")
    council.add_argument("--official-council", action="store_true")
    run.add_argument("--local-ollama", action="store_true",
                     help="Use installed models on loopback Ollama and local embeddings")
    commands.add_parser("report").add_argument("run")
    args = parser.parse_args()
    if args.command == "download":
        from .download import download
        download(args.model)
    elif args.command == "prepare":
        from .corpus import prepare_sources
        from .split import freeze
        print(prepare_sources())
        print(freeze()["counts"])
    elif args.command == "audit":
        from .corpus import load_tasks
        from .settings import DATA, read_json
        print("QA:", {task: len(rows) for task, rows in load_tasks().items()})
        print("Corpus:", read_json(DATA / "corpus_manifest.json"))
        print("Split:", read_json(DATA / "split.json")["counts"])
    elif args.command == "index-vector":
        from .vector import build_vectors
        print(build_vectors())
    elif args.command == "index-graph":
        from .graph import build_graph
        if args.limit is not None and args.limit < 1:
            parser.error("--limit must be positive")
        print(build_graph(args.limit))
    elif args.command == "benchmark":
        from .benchmark import run_experiment
        if any(value < 1 for value in (args.budget, args.top_k, args.output_tokens, args.per_task or 1)):
            parser.error("Numerical limits must be positive")
        if args.per_task == 0 or len(set(args.systems)) != len(args.systems) or len(set(args.tasks)) != len(args.tasks):
            parser.error("Use a positive sample cap and unique tasks and systems")
        if args.local_ollama and args.official_council:
            parser.error("Choose either --local-ollama or --official-council")
        run_experiment(args)
    elif args.command == "report":
        from .report import export
        from .settings import RUNS, read_json
        if not (RUNS / args.run).resolve().is_relative_to(RUNS.resolve()):
            parser.error("Provide a run directory name")
        path = RUNS / args.run
        print(export(path, read_json(path / "run_manifest.json"))["status"])


if __name__ == "__main__":
    main()
