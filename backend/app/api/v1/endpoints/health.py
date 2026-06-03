"""
Health Endpoint

Responsibilities:
- Liveness probe (GET /) — is the app running?
- Readiness probe (/ready) — are all dependencies reachable?
"""

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter()


class HealthStatus(BaseModel):
    status: str
    version: str
    dependencies: dict[str, str]


class LivenessStatus(BaseModel):
    status: str
    version: str
    sprint: int


@router.get("/", response_model=LivenessStatus)
async def health_check() -> LivenessStatus:
    """Liveness probe — returns 200 if the app is running."""
    return LivenessStatus(
        status="ok",
        version=settings.APP_VERSION,
        sprint=1,
    )


@router.get("/ready", response_model=HealthStatus)
async def readiness_check() -> HealthStatus:
    """
    Readiness probe — checks all downstream dependencies.
    Returns 200 only if vector DB, LLM gateway, and database are reachable.
    """
    # TODO: Sprint 1 — implement actual dependency health checks
    return HealthStatus(
        status="not_implemented",
        version=settings.APP_VERSION,
        dependencies={
            "vector_db": "not_checked",
            "llm_gateway": "not_checked",
            "database": "not_checked",
        },
    )
