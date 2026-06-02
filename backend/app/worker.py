import asgi
from workers import WorkerEntrypoint

_app = None

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        global _app
        if _app is None:
            # Lazy-load FastAPI application to keep initial cold-start CPU time minimal
            from main import app
            _app = app
        return await asgi.fetch(_app, request, self.env)
