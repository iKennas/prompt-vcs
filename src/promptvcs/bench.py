import os
import time

import requests


def _stub(prompt, user_input):
    # deterministic offline reply so demos/tests don't need a server
    words = (prompt + " " + user_input).split()
    return " ".join(words[:40])


def run(prompt, user_input, timeout=60):
    """Send prompt+input to an OpenAI-compatible chat endpoint.

    Returns (text, latency_seconds). Falls back to a local stub when no
    API key is configured.
    """
    base = os.environ.get("PVCS_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("PVCS_MODEL", "gpt-4o-mini")
    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("PVCS_API_KEY")

    start = time.perf_counter()
    if not key and "localhost" not in base and "127.0.0.1" not in base:
        text = _stub(prompt, user_input)
        return text, time.perf_counter() - start

    resp = requests.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {key or 'local'}"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_input},
            ],
        },
        timeout=timeout,
    )
    resp.raise_for_status()
    text = resp.json()["choices"][0]["message"]["content"]
    return text, time.perf_counter() - start


def score(text, keywords):
    """Cheap heuristic: fraction of expected keywords present + brevity bonus."""
    if not keywords:
        return 0.0
    hits = sum(1 for k in keywords if k.lower() in text.lower())
    coverage = hits / len(keywords)
    brevity = max(0.0, 1 - len(text.split()) / 400)
    return round(0.8 * coverage + 0.2 * brevity, 3)
