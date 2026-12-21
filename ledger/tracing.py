"""Langfuse tracing for the harness, self-hosted (docker-compose.langfuse.yml). Without Langfuse keys in the
environment the client does nothing, so tests and plain runs work without it."""
from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path: Path = ROOT / ".env") -> None:
    """The Langfuse keys and address from the repo's .env (not committed), without overriding the environment."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            if k.startswith("LANGFUSE_"):
                os.environ.setdefault(k.strip(), v.strip())
    if "LANGFUSE_HOST" in os.environ:
        os.environ.setdefault("LANGFUSE_BASE_URL", os.environ["LANGFUSE_HOST"])


def enabled() -> bool:
    return bool(os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"))


def client():
    from langfuse import get_client
    return get_client()


class _Nothing:
    def update(self, **_):
        return self


@contextmanager
def observe(name: str, as_type: str = "span", **kw):
    """A Langfuse observation nested under the current one, or nothing when Langfuse isn't configured."""
    if not enabled():
        yield _Nothing()
        return
    with client().start_as_current_observation(name=name, as_type=as_type, **kw) as obs:
        yield obs
