"""
API v1 — Router Registration

Wires all endpoint modules into a single v1 router.
Feature-flagged routes use the require_feature() dependency — the router
is always registered so tests can exercise the 403 path without import tricks.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import documents, exchange, health, search, translate

router = APIRouter()

router.include_router(health.router, prefix="/health", tags=["health"])
router.include_router(search.router, prefix="/search", tags=["search"])
router.include_router(documents.router, prefix="/documents", tags=["documents"])
router.include_router(translate.router, prefix="/translate", tags=["translate"])

# Sprint 3 — Matrix cross-border exchange (gated by require_feature dependency)
router.include_router(exchange.router, prefix="/exchange", tags=["exchange"])
