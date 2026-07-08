# SPDX-License-Identifier: AGPL-3.0-or-later
"""Zero-dependency web server for the contribution analytics dashboard.

Built on :mod:`http.server` so it runs with a bare ``python3``. Serves a small
single-page dashboard plus JSON/CSV/Markdown report endpoints.

Routes:
    GET /                → dashboard HTML
    GET /api/report      → JSON report (add ?refresh=1 to re-import sources)
    GET /api/report.csv  → CSV download
    GET /api/report.md   → Markdown download
    GET /api/health      → liveness probe
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .config import Settings
from .exporters import to_csv, to_json, to_markdown
from .models import Report
from .pipeline import generate_report

_STATIC_DIR = Path(__file__).parent / "static"


class ReportCache:
    """Thread-safe lazy cache for the generated report."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._lock = threading.Lock()
        self._report: Report | None = None

    def get(self, refresh: bool = False) -> Report:
        with self._lock:
            if self._report is None or refresh:
                self._report = generate_report(self.settings)
            return self._report


def make_handler(cache: ReportCache) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "ContribAnalytics/0.1"

        def log_message(self, *args):  # noqa: D401 - silence default noisy logging
            pass

        def _send(self, status: int, body: bytes, content_type: str, download: str | None = None):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            if download:
                self.send_header("Content-Disposition", f'attachment; filename="{download}"')
            self.end_headers()
            self.wfile.write(body)

        def _send_text(self, status: int, text: str, content_type: str, download=None):
            self._send(status, text.encode("utf-8"), content_type, download)

        def do_GET(self):  # noqa: N802 - required signature
            parsed = urlparse(self.path)
            route = parsed.path
            params = parse_qs(parsed.query)
            refresh = params.get("refresh", ["0"])[0] in ("1", "true", "yes")

            try:
                if route in ("/", "/index.html"):
                    self._serve_static("index.html", "text/html; charset=utf-8")
                elif route == "/api/health":
                    self._send_text(200, json.dumps({"status": "ok"}), "application/json")
                elif route == "/api/report":
                    report = cache.get(refresh=refresh)
                    self._send_text(200, to_json(report), "application/json; charset=utf-8")
                elif route == "/api/report.csv":
                    report = cache.get(refresh=refresh)
                    self._send_text(
                        200, to_csv(report), "text/csv; charset=utf-8", "contribution-report.csv"
                    )
                elif route == "/api/report.md":
                    report = cache.get(refresh=refresh)
                    self._send_text(
                        200,
                        to_markdown(report),
                        "text/markdown; charset=utf-8",
                        "contribution-report.md",
                    )
                else:
                    self._send_text(404, json.dumps({"error": "not found"}), "application/json")
            except BrokenPipeError:  # pragma: no cover - client disconnect
                pass
            except Exception:  # pragma: no cover - defensive
                self._send_text(
                    500, json.dumps({"error": "internal server error"}), "application/json; charset=utf-8"
                )

        def _serve_static(self, name: str, content_type: str):
            path = _STATIC_DIR / name
            if not path.exists():
                self._send_text(404, "not found", "text/plain")
                return
            self._send(200, path.read_bytes(), content_type)

    return Handler


def serve(settings: Settings | None = None) -> None:
    """Start the dashboard server (blocking)."""

    settings = settings or Settings.from_env()
    cache = ReportCache(settings)
    handler = make_handler(cache)
    httpd = ThreadingHTTPServer((settings.host, settings.port), handler)
    url = f"http://{settings.host}:{settings.port}"
    print(f"EvidenceEU Contribution Analytics running at {url}")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:  # pragma: no cover
        print("\nShutting down.")
    finally:
        httpd.server_close()
