"""
Health Endpoint

Responsibilities:
- Liveness probe (/health) — is the app running?
- Readiness probe (/health/ready) — are all dependencies reachable?
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthStatus(BaseModel):
    status: str
    version: str
    dependencies: dict[str, str]


@router.get("/ready", response_model=HealthStatus)
async def readiness_check() -> HealthStatus:
    """
    Readiness probe — checks all downstream dependencies.
    Returns 200 only if vector DB, LLM gateway, and database are reachable.
    """
    # TODO: Sprint 1 — implement actual dependency health checks
    return HealthStatus(
        status="not_implemented",
        version="0.1.0",
        dependencies={
            "vector_db": "not_checked",
            "llm_gateway": "not_checked",
            "database": "not_checked",
        },
    )
