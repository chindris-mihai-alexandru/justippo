from unittest.mock import MagicMock, patch

import pytest
from fastapi import Request, Response

from app.core.middleware import DatadogMetricsMiddleware
from app.integrations.datadog import build_metric_series, build_search_stage_series


def test_request_metrics_use_datadog_v1_point_tuples():
    payload = build_metric_series(
        route="/api/v1/health/",
        method="GET",
        status=200,
        duration_ms=42.5,
        env="production",
    )

    duration, count = payload["series"]
    assert duration["points"][0][1] == 42.5
    assert count["points"][0][1] == 1
    assert all(isinstance(metric["points"][0], list) for metric in payload["series"])
    assert all(len(metric["points"][0]) == 2 for metric in payload["series"])


def test_search_stage_metric_contains_only_fixed_privacy_safe_tags():
    payload = build_search_stage_series(
        stage="hindsight_recall",
        outcome="success",
        duration_ms=123.4,
        env="production",
    )

    metric = payload["series"][0]
    assert metric["metric"] == "evidence_eu.search.stage.duration"
    assert metric["points"][0][1] == 123.4
    assert len(metric["points"][0]) == 2
    assert metric["tags"] == [
        "stage:hindsight_recall",
        "outcome:success",
        "env:production",
    ]
    assert "query" not in repr(payload).lower()


@pytest.fixture
def mock_request():
    request = MagicMock(spec=Request)
    request.url.path = "/test-endpoint"
    request.method = "GET"
    request.scope = {"type": "http"}
    return request


@pytest.mark.asyncio
async def test_datadog_metrics_middleware_success(mock_request):
    app = MagicMock()
    middleware = DatadogMetricsMiddleware(app)

    async def call_next_mock(req):
        return Response(status_code=200)

    with (
        patch("app.integrations.datadog.build_metric_series") as mock_build,
        patch("app.integrations.datadog.ship_metrics") as mock_ship,
    ):
        mock_build.return_value = [{"metric": "test"}]

        response = await middleware.dispatch(mock_request, call_next_mock)

        assert response.status_code == 200

        assert mock_build.call_count == 1
        assert mock_ship.call_count == 1

        call_kwargs = mock_build.call_args[1]
        assert call_kwargs["status"] == 200


@pytest.mark.asyncio
async def test_datadog_metrics_middleware_exception(mock_request):
    app = MagicMock()
    middleware = DatadogMetricsMiddleware(app)

    async def call_next_mock(req):
        raise ValueError("Simulated Exception")

    with (
        patch("app.integrations.datadog.build_metric_series") as mock_build,
        patch("app.integrations.datadog.ship_metrics") as mock_ship,
    ):
        mock_build.return_value = [{"metric": "test"}]

        with pytest.raises(ValueError, match="Simulated Exception"):
            await middleware.dispatch(mock_request, call_next_mock)

        assert mock_build.call_count == 1
        assert mock_ship.call_count == 1

        call_kwargs = mock_build.call_args[1]
        assert call_kwargs["status"] == 500
