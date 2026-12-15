#!/bin/bash
set -euo pipefail

export PYTHONPATH=src
uv sync --locked --no-dev

# Model installation is local to Ollama. Start evidence retrieval even if
# the public model registry is temporarily unavailable.
.venv/bin/python -u deploy/warm_model.py &

.venv/bin/python -m customsghost download
if [ ! -s "$CUSTOMSGHOST_DATA/corpus_manifest.json" ]; then
    .venv/bin/python -m customsghost prepare
fi
if [ ! -s "$CUSTOMSGHOST_DATA/vectors/manifest.json" ]; then
    index_archive=$(mktemp)
    trap 'rm -f "$index_archive"' EXIT
    curl -fsSL --retry 3 -o "$index_archive" \
        https://github.com/harishkotra/CustomsGhost/releases/download/tide-e5-index-v1/customsghost-e5-index.tar.gz
    echo "02b8d2fadf966930ba0897b791933018b20daa24d26e3799cae0edc639b37817  $index_archive" | sha256sum -c -
    mkdir -p "$CUSTOMSGHOST_DATA/vectors"
    tar -xzf "$index_archive" -C "$CUSTOMSGHOST_DATA/vectors" parent.npy vectors.npy
    tar -xzf "$index_archive" -C "$CUSTOMSGHOST_DATA/vectors" manifest.json
    rm -f "$index_archive"
    trap - EXIT
fi

.venv/bin/python - <<'PY'
import time
from urllib.error import URLError
from urllib.request import urlopen

for attempt in range(60):
    try:
        with urlopen("http://hydradb:9090/readyz", timeout=2):
            break
    except (URLError, TimeoutError):
        time.sleep(2)
else:
    raise SystemExit("HydraDB did not become ready")
PY
if [ ! -s "$CUSTOMSGHOST_DATA/hydradb/full-manifest.json" ]; then
    .venv/bin/python -m customsghost.backends.hydradb --scope full
fi
exec .venv/bin/python -m uvicorn customsghost.api:app --host 0.0.0.0 --port 3000 --limit-concurrency 12
