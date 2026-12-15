"""Install the live demo model from Ollama's public registry if needed."""

import json
import os
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

base = os.environ["LLM_BASE_URL"].removesuffix("/v1")
model = os.environ["LLM_MODEL"]
for attempt in range(12):
    try:
        with urlopen(f"{base}/api/status", timeout=5) as response:
            if json.load(response)["cloud"]["disabled"] is not True:
                raise SystemExit("Ollama cloud features must be disabled")
        with urlopen(f"{base}/api/tags", timeout=5) as response:
            installed = {item["name"] for item in json.load(response)["models"]}
        if model not in installed:
            request = Request(
                f"{base}/api/pull", json.dumps({"model": model, "stream": False}).encode(),
                {"Content-Type": "application/json"},
            )
            with urlopen(request, timeout=1800) as response:
                if json.load(response).get("status") != "success":
                    raise ValueError("Ollama did not complete the model pull")
        print(f"Local demo model ready: {model}")
        break
    except (URLError, TimeoutError, ValueError) as exc:
        print(f"Model setup attempt {attempt + 1}: {type(exc).__name__}")
        time.sleep(5)
