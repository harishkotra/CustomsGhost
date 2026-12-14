import os
import time

import httpx
import numpy as np
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from tokenizers import Tokenizer

from .corpus import CORPUS_FILE, load_corpus
from .settings import DATA, E5_REV, digest, read_json, write_json

VECTOR = DATA / "vectors"
EMBED_SIZE = 448
OVERLAP = 56


class Embedder:
    def __init__(self):
        self.base_url = os.getenv("EMBEDDING_BASE_URL", "").rstrip("/")
        if self.base_url:
            self.model = os.environ["EMBEDDING_MODEL"]
        else:
            from onnxruntime import InferenceSession, SessionOptions
            options = SessionOptions()
            options.intra_op_num_threads = int(os.getenv("EMBEDDING_THREADS", "3"))
            options.inter_op_num_threads = 1
            self.model_file = DATA / "models/e5/model.onnx"
            self.session = InferenceSession(str(self.model_file), options, providers=["CPUExecutionProvider"])
            self.model = f"Xenova/multilingual-e5-small@{E5_REV}"
        self.tokenizer = Tokenizer.from_file(str(DATA / "models/e5/tokenizer.json"))

    def embed(self, texts, query=False):
        if self.base_url:
            key = os.getenv("EMBEDDING_API_KEY")
            headers = {"Authorization": f"Bearer {key}"} if key else {}
            response = httpx.post(f"{self.base_url}/embeddings", headers=headers, timeout=120,
                                  json={"model": self.model, "input": texts})
            response.raise_for_status()
            items = sorted(response.json()["data"], key=lambda item: item["index"])
            if [item["index"] for item in items] != list(range(len(texts))):
                raise ValueError("Embedding response count or ordering is inconsistent")
            vectors = np.asarray([item["embedding"] for item in items], dtype=np.float32)
        else:
            prefix = "query: " if query else "passage: "
            items = self.tokenizer.encode_batch([prefix + text for text in texts])
            lengths = [min(512, len(item.ids)) for item in items]
            width = max(lengths)
            ids = np.full((len(texts), width), 1, dtype=np.int64)
            mask = np.zeros_like(ids)
            for index, item in enumerate(items):
                size = lengths[index]
                ids[index, :size] = item.ids[:size]
                mask[index, :size] = 1
            inputs = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
            required = {item.name for item in self.session.get_inputs()}
            values = self.session.run(None, {key: value for key, value in inputs.items() if key in required})[0]
            vectors = (values * mask[..., None]).sum(axis=1, dtype=np.float32) / mask.sum(axis=1)[:, None]
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        if not np.isfinite(vectors).all() or (norms == 0).any():
            raise ValueError("Invalid embedding vectors")
        return (vectors / norms).astype(np.float32)

    def chunks(self, text):
        offsets = self.tokenizer.encode(text, add_special_tokens=False).offsets
        if len(offsets) <= EMBED_SIZE:
            yield text
            return
        for start in range(0, len(offsets), EMBED_SIZE - OVERLAP):
            end = min(len(offsets), start + EMBED_SIZE)
            yield text[offsets[start][0]:offsets[end - 1][1]]
            if end == len(offsets):
                break


def build_vectors():
    started = time.monotonic()
    embedder = Embedder()
    rows = load_corpus()
    VECTOR.mkdir(parents=True, exist_ok=True)
    signature = {
        "corpus_sha256": digest(CORPUS_FILE), "model": embedder.model, "base_url": embedder.base_url,
        "model_sha256": digest(embedder.model_file) if not embedder.base_url else None,
        "tokenizer_sha256": digest(DATA / "models/e5/tokenizer.json"),
        "chunk_tokens": EMBED_SIZE, "overlap_tokens": OVERLAP, "batch": 24,
    }
    signature_path = VECTOR / "signature.json"
    if signature_path.exists() and read_json(signature_path) != signature:
        raise ValueError(f"Vector config changed. Use a fresh index path or move {VECTOR}.")
    write_json(signature_path, signature)
    entries = []
    for index, row in enumerate(rows):
        for chunk in embedder.chunks(row["text"]):
            entries.append((index, chunk))
    ordered = sorted(enumerate(entries), key=lambda pair: len(pair[1][1]))
    batches = []
    paid = bool(embedder.base_url and os.getenv("EMBEDDING_API_KEY"))
    missing = sum(not (VECTOR / f"batch-{offset // 24:04}.npy").exists()
                  for offset in range(0, len(ordered), 24))
    tokens = sum(len(embedder.tokenizer.encode(chunk).ids) for _, chunk in entries)
    print(f"Vector index: {len(entries)} chunks, {tokens:,} E5 tokens, {missing} pending batches", flush=True)
    if paid and missing:
        budget = float(os.getenv("MAX_EMBEDDING_BUDGET_USD", "0"))
        unit = float(os.getenv("EMBEDDING_USD_PER_MILLION", "0"))
        if not (budget > 0 and unit > 0 and unit * tokens / 1e6 <= budget):
            raise ValueError("Set positive embedding prices and an adequate MAX_EMBEDDING_BUDGET_USD")
    for offset in range(0, len(ordered), 24):
        group = ordered[offset:offset + 24]
        path = VECTOR / f"batch-{offset // 24:04}.npy"
        if path.exists():
            vectors = np.load(path, allow_pickle=False)
        else:
            vectors = embedder.embed([item[1][1] for item in group])
            temporary = path.with_suffix(".tmp.npy")
            np.save(temporary, vectors, allow_pickle=False)
            temporary.replace(path)
        batches.append(vectors)
        if offset % 960 == 0:
            print(f"Vector index {offset}/{len(entries)}", flush=True)
    vectors = np.concatenate(batches)
    order = np.argsort([item[0] for item in ordered])
    np.save(VECTOR / "vectors.tmp.npy", vectors[order], allow_pickle=False)
    (VECTOR / "vectors.tmp.npy").replace(VECTOR / "vectors.npy")
    np.save(VECTOR / "parent.tmp.npy", [item[0] for item in entries], allow_pickle=False)
    (VECTOR / "parent.tmp.npy").replace(VECTOR / "parent.npy")
    manifest = {**signature, "source_records": len(rows), "vectors": len(entries),
                "embedding_tokens_estimate": tokens, "seconds": round(time.monotonic() - started, 2),
                "embedding_calls_this_run": missing if embedder.base_url else 0,
                "estimated_api_usd": tokens * float(os.getenv("EMBEDDING_USD_PER_MILLION", "0")) / 1e6 if paid else 0}
    write_json(VECTOR / "manifest.json", manifest)
    return manifest


class VectorIndex:
    def __init__(self, rows):
        self.embedder = Embedder()
        manifest = read_json(VECTOR / "manifest.json")
        if (manifest["corpus_sha256"] != digest(CORPUS_FILE) or manifest["model"] != self.embedder.model
                or manifest["base_url"] != self.embedder.base_url):
            raise ValueError("Vector index is stale or uses a different embedding provider")
        self.rows = rows
        self.vectors = np.load(VECTOR / "vectors.npy", mmap_mode="r", allow_pickle=False)
        self.parents = np.load(VECTOR / "parent.npy", allow_pickle=False)
        self.lexical = TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=2,
                                       max_features=160_000, sublinear_tf=True, dtype=np.float32)
        self.terms: csr_matrix = self.lexical.fit_transform(
            " ".join((row["title"], row["document"], row["text"][:6000])) for row in rows
        )

    def rank(self, query, strong=False, query_vector=None):
        if query_vector is None:
            query_vector = self.embedder.embed([query], query=True)[0]
        scores = self.vectors @ query_vector
        values = np.full(len(self.rows), -np.inf, dtype=np.float32)
        np.maximum.at(values, self.parents, scores)
        order = np.argsort(-values, kind="stable")
        if strong:
            words = (self.terms @ self.lexical.transform([query]).T).toarray().ravel()
            # Reciprocal rank helps avoid mixing incompatible dense and sparse score scales.
            fusion = np.zeros(len(words))
            fusion[order] = 1.0 / (35 + np.arange(len(words)))
            lexical = [i for i in np.argsort(-words, kind="stable")[:100] if words[i] > 0]
            fusion[lexical] += 0.65 / (35 + np.arange(len(lexical)))
            values, order = fusion, np.argsort(-fusion, kind="stable")
        return [(self.rows[i], float(values[i])) for i in order]
