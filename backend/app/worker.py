from typing import Any

import asgi
from workers import WorkerEntrypoint

_app = None

class Default(WorkerEntrypoint):  # type: ignore[misc]
    async def fetch(self, request: Any) -> Any:
        global _app
        if _app is None:
            # Lazy-load FastAPI application to keep initial cold-start CPU time minimal
            from main import app
            _app = app
        return await asgi.fetch(_app, request, self.env)
