"""The episode's local models through Ollama (container bl1-ollama): qwen3:8b with thinking off writes the answers,
bge-m3 embeds questions, chunks and provisions."""
from __future__ import annotations

import os

import httpx

OLLAMA = os.environ.get("BL1_OLLAMA", "http://127.0.0.1:11441")
CHAT_MODEL = os.environ.get("BL1_CHAT_MODEL", "qwen3:8b")
EMBED_MODEL = os.environ.get("BL1_EMBED_MODEL", "bge-m3")
_client = httpx.Client(timeout=1800)


def chat(system: str, user: str, max_tokens: int = 700, seed: int = 7) -> str:
    """One answer. Temperature 0 and a fixed seed; thinking off; at most `max_tokens` written (a JSON-mode loop or a
    rambling answer can't run to the end of the context)."""
    r = _client.post(f"{OLLAMA}/api/chat", json={
        "model": CHAT_MODEL, "stream": False, "think": False,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "options": {"temperature": 0, "seed": seed, "num_predict": max_tokens, "num_ctx": 12288},
    })
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def embed(texts: list[str], batch: int = 16) -> list[list[float]]:
    out: list[list[float]] = []
    for i in range(0, len(texts), batch):
        r = _client.post(f"{OLLAMA}/api/embed", json={"model": EMBED_MODEL, "input": texts[i:i + batch]})
        r.raise_for_status()
        out.extend(r.json()["embeddings"])
    return out
