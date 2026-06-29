"""
Unit tests for Cloudflare Worker env binding bridge.

The Python Worker receives secrets as Cloudflare env bindings. `worker.py` must
copy each binding into `os.environ` before pydantic-settings is imported.
"""

from __future__ import annotations

import sys
from types import ModuleType


class _WorkerEnv:
    """Mock Cloudflare Worker env object.

    Pyodide's JS-proxied env exposes bindings via getattr().
    This mock supports that pattern.
    """

    def __init__(self, **kwargs: str) -> None:
        self._data = kwargs

    def __getattr__(self, key: str) -> str:
        if key.startswith("_"):
            raise AttributeError(key)
        try:
            return self._data[key]
        except KeyError:
            raise AttributeError(key) from None


def test_worker_bridges_ai_gateway_authorization(monkeypatch) -> None:
    """CF_AIG_AUTHORIZATION must be available to gateway.py in production."""
    asgi_stub = ModuleType("asgi")
    asgi_stub.fetch = object()
    workers_stub = ModuleType("workers")
    workers_stub.WorkerEntrypoint = object
    monkeypatch.setitem(sys.modules, "asgi", asgi_stub)
    monkeypatch.setitem(sys.modules, "workers", workers_stub)

    from app.worker import _bridge_env

    monkeypatch.delenv("CF_AIG_AUTHORIZATION", raising=False)

    _bridge_env(_WorkerEnv(CF_AIG_AUTHORIZATION="fresh-aig-token"))

    import os

    assert os.environ["CF_AIG_AUTHORIZATION"] == "fresh-aig-token"


def test_bridge_skips_missing_keys(monkeypatch) -> None:
    """Bindings absent from the env object must not be written to os.environ."""
    asgi_stub = ModuleType("asgi")
    asgi_stub.fetch = object()
    workers_stub = ModuleType("workers")
    workers_stub.WorkerEntrypoint = object
    monkeypatch.setitem(sys.modules, "asgi", asgi_stub)
    monkeypatch.setitem(sys.modules, "workers", workers_stub)

    from app.worker import _bridge_env

    monkeypatch.delenv("CF_AIG_AUTHORIZATION", raising=False)

    _bridge_env(_WorkerEnv())  # empty env — no bindings

    import os

    assert "CF_AIG_AUTHORIZATION" not in os.environ
