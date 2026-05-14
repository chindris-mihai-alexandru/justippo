"""
API v1 — Router Registration

Wires all endpoint modules into a single v1 router.
Feature-flagged routes (Matrix exchange, Phase 2) are conditionally registered.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import documents, health, search, translate
from app.core.config import settings

router = APIRouter()

router.include_router(health.router, prefix="/health", tags=["health"])
router.include_router(search.router, prefix="/search", tags=["search"])
router.include_router(documents.router, prefix="/documents", tags=["documents"])
router.include_router(translate.router, prefix="/translate", tags=["translate"])

# Sprint 3 — Matrix cross-border exchange (feature-flagged)
if settings.ENABLE_MATRIX_EXCHANGE:
    from app.api.v1.endpoints import exchange
    router.include_router(exchange.router, prefix="/exchange", tags=["exchange"])

# Phase 2 — Healthcare endpoints (never enabled during capstone)
if settings.ENABLE_HEALTHCARE_PHASE2:
    from app.api.v1.endpoints import healthcare  # type: ignore[attr-defined]
    router.include_router(healthcare.router, prefix="/healthcare", tags=["healthcare"])
