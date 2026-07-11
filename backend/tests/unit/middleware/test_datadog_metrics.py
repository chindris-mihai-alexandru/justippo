from unittest.mock import MagicMock, patch

import pytest
from fastapi import Request, Response

from app.core.middleware import DatadogMetricsMiddleware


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
