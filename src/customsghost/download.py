"""Fetch precisely the public source, QA and scorer files used by the prototype."""
import shutil
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from urllib.request import urlopen

from .corpus import BASE_URL, RAG
from .settings import DATA, E5_REV, QWEN_REV, TASKS

QWEN_TOKENIZER_REV = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"


def fetch(url, target):
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".part")
    with urlopen(url, timeout=120) as response, temporary.open("wb") as stream:
        size = response.headers.get("Content-Length")
        shutil.copyfileobj(response, stream, length=1024 * 1024)
    if size and temporary.stat().st_size != int(size):
        raise OSError(f"Incomplete download for {target.name}")
    temporary.replace(target)


def download(model=False):
    root = DATA / "upstream"
    paths = [
        (RAG + "JSON/simplified_corpus.json", root / "simplified_corpus.json"),
        ("LICENSE", root / "TIDE-LICENSE"),
        *((RAG + f"concept_qa_by_type/{task}.json", root / "qa" / f"{task}.json") for task in TASKS),
        *((RAG + name, root / "scorers" / name)
          for name in ("rag_lib/eval_lib.py", "rubric_scoring.py", "llm_council.py")),
    ]
    assets = [(BASE_URL + quote(path), target) for path, target in paths]
    assets += [
        (f"https://huggingface.co/Xenova/multilingual-e5-small/resolve/{E5_REV}/onnx/model_quantized.onnx?download=true",
         DATA / "models/e5/model.onnx"),
        (f"https://huggingface.co/Xenova/multilingual-e5-small/resolve/{E5_REV}/tokenizer.json",
         DATA / "models/e5/tokenizer.json"),
        (f"https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/{QWEN_TOKENIZER_REV}/tokenizer.json",
         DATA / "models/qwen-tokenizer.json"),
    ]
    if model:
        assets.append((
            f"https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/{QWEN_REV}/qwen2.5-1.5b-instruct-q4_k_m.gguf?download=true",
            DATA / "models/qwen.gguf",
        ))
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(lambda asset: fetch(*asset), assets))
