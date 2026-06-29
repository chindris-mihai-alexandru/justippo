"""
Cloudflare Python Worker entry point.

Wrangler flattens app/ to the bundle root (/session/metadata/), so
`api/`, `core/`, `main.py` etc. are all at the top level — but the
application code uses `from app.xxx import ...` everywhere.

Fix: inject a synthetic `app` namespace package whose __path__ points
at /session/metadata, so Python's import machinery resolves
`app.api`, `app.core`, etc. against the bundle root.
"""

import os
import sys
import types
from typing import Any

import asgi
from workers import WorkerEntrypoint

# ── Synthetic `app` namespace ─────────────────────────────────────────────────
# Wrangler places this file at /session/metadata/worker.py.
# Everything that was under app/ is now a sibling of this file.
# We need `import app.main` → finds /session/metadata/main.py, etc.
_bundle_root = "/session/metadata"

if "app" not in sys.modules:
    _app_ns = types.ModuleType("app")
    _app_ns.__path__ = [_bundle_root]
    _app_ns.__package__ = "app"
    _app_ns.__spec__ = None
    sys.modules["app"] = _app_ns

_asgi_app = None

# Env var names that Cloudflare injects as Worker bindings (vars + secrets).
# We copy them into os.environ so pydantic-settings can read them on startup.
_ENV_BINDINGS = [
    "APP_SECRET_KEY",
    "APP_ENV",
    "APP_VERSION",
    "CF_ACCOUNT_ID",
    "CF_API_TOKEN",
    "CLOUDFLARE_ACCOUNT_ID",
    "CLOUDFLARE_API_TOKEN",
    "CLOUDFLARE_GATEWAY_ID",
    "CF_AIG_AUTHORIZATION",
    "MISTRAL_API_KEY",
    "CF_WORKERS_AI_API_TOKEN",
    "MATRIX_ACCESS_TOKEN",
    "MATRIX_HOMESERVER_URL",
    "MATRIX_DEVICE_ID",
    "MATRIX_CLIENT_ID",
    "MATRIX_CLIENT_SECRET",
    "HINDSIGHT_API_URL",
    "SENTRY_DSN",
    "DATADOG_API_KEY",
]


def _bridge_env(env: Any) -> None:
    """Copy Cloudflare Worker env bindings into os.environ for pydantic-settings.

    Always overwrites — Worker secrets must win over .env file values that
    pywrangler may have loaded into os.environ before this code runs.

    Tries env[key] first (Pyodide JS proxy), falls back to getattr() (standard Python).
    Sets _BRIDGE_RESULT marker for diagnostic endpoint.
    """
    results: list[str] = []
    errors: list[str] = []

    # Type diagnostics — what is env in Pyodide?
    try:
        os.environ["_ENV_TYPE"] = type(env).__name__
        os.environ["_ENV_REPR"] = repr(env)[:200]
    except Exception as exc:  # noqa: BLE001
        os.environ["_ENV_TYPE"] = f"error:{exc}"

    for key in _ENV_BINDINGS:
        val = None
        err_msg = ""
        # Method 1: env[key] (Pyodide JS proxy bracket access)
        try:
            val = env[key]
        except Exception as exc:  # noqa: BLE001
            err_msg = f"getitem:{type(exc).__name__}:{exc}"
        # Method 2: getattr(env, key) (Python attribute access)
        if val is None:
            try:
                val = getattr(env, key, None)
                if val is None and not hasattr(env, key):
                    err_msg += "|getattr:missing"
            except Exception as exc:  # noqa: BLE001
                err_msg += f"|getattr:{type(exc).__name__}:{exc}"
        if val is not None:
            os.environ[key] = str(val)
            results.append(key)
        elif err_msg:
            errors.append(f"{key}:{err_msg}")

    os.environ["_BRIDGE_RESULT"] = ",".join(results)
    os.environ["_BRIDGE_COUNT"] = str(len(results))
    os.environ["_BRIDGE_ERRORS"] = ";".join(errors) if errors else "none"


class Default(WorkerEntrypoint):  # type: ignore[misc]
    async def on_fetch(self, request: Any, env: Any = None, ctx: Any = None) -> Any:
        global _asgi_app
        # Bridge bindings first so pydantic-settings sees them on first import
        # Also try importing env from cloudflare.workers (official Pyodide pattern)
        effective_env = env
        if effective_env is None:
            try:
                from cloudflare.workers import env as cf_env  # noqa: PLC0415

                effective_env = cf_env
            except Exception:  # noqa: BLE001
                pass
        if effective_env is not None:
            _bridge_env(effective_env)
        if _asgi_app is None:
            import starlette.datastructures

            # Now resolves: /session/metadata/main.py → app.main
            from app.main import app as fastapi_app  # noqa: PLC0415

            # Patch Starlette's Spool file size to prevent Pyodide disk I/O crash on >1MB files
            starlette.datastructures.UploadFile.spool_max_size = 100 * 1024 * 1024  # type: ignore[attr-defined]

            _asgi_app = fastapi_app
        return await asgi.fetch(_asgi_app, request, self.env)
