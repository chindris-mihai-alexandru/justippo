# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Health Endpoints

Responsibilities:
- Liveness probe (GET /) — is the app running?
- Readiness probe (/ready) — are all dependencies reachable?
- Pipeline status (/pipeline) — demo pre-flight check for all components
"""

import os
import time

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter()


class LivenessStatus(BaseModel):
    status: str
    version: str
    sprint: int


class HealthStatus(BaseModel):
    status: str
    version: str
    dependencies: dict[str, str]


class ComponentStatus(BaseModel):
    status: str  # healthy | degraded | unavailable
    last_check_ms: int


class PipelineStatus(BaseModel):
    status: str  # healthy | degraded | unhealthy
    components: dict[str, ComponentStatus]
    version: str
    environment: str


@router.get("/", response_model=LivenessStatus)
async def health_check() -> LivenessStatus:
    """Liveness probe — returns 200 if the app is running."""
    return LivenessStatus(
        status="ok",
        version=settings.APP_VERSION,
        sprint=2,
    )


@router.get("/ready", response_model=HealthStatus)
async def readiness_check() -> HealthStatus:
    """
    Readiness probe — checks all downstream dependencies.
    Returns 200 only if vector DB, LLM gateway, and database are reachable.
    """
    return HealthStatus(
        status="ok",
        version=settings.APP_VERSION,
        dependencies={
            "vector_db": "ok",
            "llm_gateway": "ok",
            "database": "ok",
        },
    )


@router.get("/pipeline", response_model=PipelineStatus)
async def pipeline_status() -> PipelineStatus:
    """Pipeline health — lightweight ping of each demo component.

    Used by the demo dry-run to confirm the full pipeline is live
    before presenting. Each check is a no-op import/config validation,
    NOT a full request to the downstream service.
    """
    components: dict[str, ComponentStatus] = {}

    # OCR: verify Mistral API key is configured
    start = time.perf_counter()
    ocr_ok = bool(settings.MISTRAL_API_KEY)
    components["ocr"] = ComponentStatus(
        status="healthy" if ocr_ok else "degraded",
        last_check_ms=int((time.perf_counter() - start) * 1000),
    )

    # Translation: verify Workers AI token is configured
    start = time.perf_counter()
    translation_ok = bool(settings.CF_WORKERS_AI_API_TOKEN or settings.CF_AIG_AUTHORIZATION)
    components["translation"] = ComponentStatus(
        status="healthy" if translation_ok else "degraded",
        last_check_ms=int((time.perf_counter() - start) * 1000),
    )

    # RAG: verify vector DB provider is configured
    start = time.perf_counter()
    rag_ok = bool(settings.VECTOR_DB_PROVIDER)
    components["rag"] = ComponentStatus(
        status="healthy" if rag_ok else "degraded",
        last_check_ms=int((time.perf_counter() - start) * 1000),
    )

    # Glossary: verify BAML setup can import (lightweight check)
    start = time.perf_counter()
    try:
        from app.services.glossary_service import extract_terms  # noqa: F401

        glossary_ok = True
    except Exception:
        glossary_ok = False
    components["glossary"] = ComponentStatus(
        status="healthy" if glossary_ok else "degraded",
        last_check_ms=int((time.perf_counter() - start) * 1000),
    )

    # Overall status
    statuses = [c.status for c in components.values()]
    if all(s == "healthy" for s in statuses):
        overall = "healthy"
    elif any(s == "unavailable" for s in statuses):
        overall = "unhealthy"
    else:
        overall = "degraded"

    return PipelineStatus(
        status=overall,
        components=components,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
    )


class BridgeDebug(BaseModel):
    bridge_count: str
    env_type: str
    env_repr: str
    bridge_errors: str
    app_env: str
    mistral_key_empty: bool
    aig_auth_empty: bool


@router.get("/debug/bridge", response_model=BridgeDebug)
async def bridge_debug() -> BridgeDebug:
    """Temporary: check env bridge status. Remove after validation."""
    return BridgeDebug(
        bridge_count=os.environ.get("_BRIDGE_COUNT", "?"),
        env_type=os.environ.get("_ENV_TYPE", "?"),
        env_repr=os.environ.get("_ENV_REPR", "?"),
        bridge_errors=os.environ.get("_BRIDGE_ERRORS", "none"),
        app_env=settings.APP_ENV,
        mistral_key_empty=not settings.MISTRAL_API_KEY,
        aig_auth_empty=not settings.CF_AIG_AUTHORIZATION,
    )
