"""The episode's local models through Ollama (container bl1-ollama): qwen3:8b with thinking off writes the answers,
bge-m3 embeds questions, chunks and provisions."""
from __future__ import annotations

import os

import httpx

from ledger.tracing import observe

OLLAMA = os.environ.get("BL1_OLLAMA", "http://127.0.0.1:11441")
CHAT_MODEL = os.environ.get("BL1_CHAT_MODEL", "qwen3:8b")
EMBED_MODEL = os.environ.get("BL1_EMBED_MODEL", "bge-m3")
_client = httpx.Client(timeout=1800)


def chat(system: str, user: str, max_tokens: int = 700, seed: int = 7, name: str = "answer") -> str:
    """One answer. Temperature 0 and a fixed seed; thinking off; at most `max_tokens` written (a JSON-mode loop or a
    rambling answer can't run to the end of the context). Traced as a Langfuse generation with its token counts."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    params = {"temperature": 0, "seed": seed, "num_predict": max_tokens, "num_ctx": 12288, "think": False}
    with observe(name, "generation", model=CHAT_MODEL, input=messages, model_parameters=params) as gen:
        r = _client.post(f"{OLLAMA}/api/chat", json={
            "model": CHAT_MODEL, "stream": False, "think": False, "messages": messages,
            "options": {k: v for k, v in params.items() if k != "think"},
        })
        r.raise_for_status()
        data = r.json()
        text = data["message"]["content"].strip()
        gen.update(output=text, usage_details={"input": data.get("prompt_eval_count", 0),
                                               "output": data.get("eval_count", 0)})
    return text


def embed(texts: list[str], batch: int = 16) -> list[list[float]]:
    out: list[list[float]] = []
    for i in range(0, len(texts), batch):
        r = _client.post(f"{OLLAMA}/api/embed", json={"model": EMBED_MODEL, "input": texts[i:i + batch]})
        r.raise_for_status()
        out.extend(r.json()["embeddings"])
    return out


def embed_query(text: str) -> list[float]:
    """One question's vector, traced as an embedding."""
    with observe("embed question", "embedding", model=EMBED_MODEL, input=text) as obs:
        vec = embed([text])[0]
        obs.update(output={"dimensions": len(vec)})
    return vec
