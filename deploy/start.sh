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
.venv/bin/python -m customsghost index-vector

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
