# SPDX-License-Identifier: AGPL-3.0-or-later
"""Minimal JSON HTTP helper built on :mod:`urllib`.

Keeps the tool dependency-free (no ``requests``/``httpx``) while still handling
pagination, auth headers, and basic rate-limit backoff.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any


class HttpError(RuntimeError):
    """Raised when an HTTP request fails after retries."""

    def __init__(self, status: int, url: str, body: str = ""):
        self.status = status
        self.url = url
        self.body = body
        super().__init__(f"HTTP {status} for {url}: {body[:200]}")


def request_json(
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    body: dict | None = None,
    timeout: float = 30.0,
    max_retries: int = 4,
) -> tuple[int, Any, dict[str, str]]:
    """Perform a JSON HTTP request with retry/backoff.

    Returns a ``(status, parsed_json, response_headers)`` tuple. Retries on
    429/5xx with exponential backoff (1s, 2s, 4s, ...).
    """

    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = {"Accept": "application/json", "User-Agent": "evidence-eu-contrib-analytics"}
    if data is not None:
        req_headers["Content-Type"] = "application/json"
    if headers:
        req_headers.update(headers)

    last_error: Exception | None = None
    for attempt in range(max_retries):
        req = urllib.request.Request(url, data=data, method=method, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (trusted host)
                raw = resp.read().decode("utf-8")
                parsed = json.loads(raw) if raw else None
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                return resp.status, parsed, resp_headers
        except urllib.error.HTTPError as exc:  # pragma: no cover - network path
            body_text = exc.read().decode("utf-8", "replace") if exc.fp else ""
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                time.sleep(2**attempt)
                last_error = exc
                continue
            raise HttpError(exc.code, url, body_text) from exc
        except urllib.error.URLError as exc:  # pragma: no cover - network path
            last_error = exc
            if attempt < max_retries - 1:
                time.sleep(2**attempt)
                continue
            raise HttpError(0, url, str(exc)) from exc

    raise HttpError(0, url, str(last_error))  # pragma: no cover
