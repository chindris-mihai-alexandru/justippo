"""Judge wiring tests use synthetic modules and mocked HTTP, never inference."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx
import pytest
from docs.testing.judge import provider
from pydantic import BaseModel


@pytest.fixture(autouse=True)
def clean_configuration(monkeypatch):
    for key in ("JUDGE_API_KEY", "LOCAL_MODEL_BASE_URL", "JUDGE_MODEL"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(provider, "get_gateway_auth_headers", lambda: {})


@pytest.fixture
def fake_models(monkeypatch):
    class Base:
        def __init__(self, model):
            self.name = model
            self.model = self.load_model()

    models = ModuleType("deepeval.models")
    models.DeepEvalBaseLLM = Base
    models.OllamaModel = Mock()
    deepeval = ModuleType("deepeval")
    deepeval.assert_test = Mock(side_effect=AssertionError("synthetic failed score"))
    metrics = ModuleType("deepeval.metrics")
    metrics.GEval = Mock()
    cases = ModuleType("deepeval.test_case")
    cases.LLMTestCase = SimpleNamespace
    cases.LLMTestCaseParams = SimpleNamespace(
        INPUT="input", ACTUAL_OUTPUT="actual_output", RETRIEVAL_CONTEXT="retrieval_context"
    )
    for name, module in (
        ("deepeval", deepeval),
        ("deepeval.models", models),
        ("deepeval.metrics", metrics),
        ("deepeval.test_case", cases),
    ):
        monkeypatch.setitem(sys.modules, name, module)
    return models


@pytest.fixture
def remote_judge(monkeypatch, fake_models):
    monkeypatch.setenv("JUDGE_API_KEY", "synthetic")
    monkeypatch.setenv("JUDGE_MODEL", "synthetic-model")
    return provider.get_judge()


def test_unconfigured_judge_skips_before_optional_imports(monkeypatch):
    optional_import = Mock()
    monkeypatch.setattr(pytest, "importorskip", optional_import)
    with pytest.raises(pytest.skip.Exception, match="opt-in"):
        provider.require_judge()
    optional_import.assert_not_called()


def test_blank_configuration_is_unconfigured(monkeypatch):
    monkeypatch.setenv("JUDGE_API_KEY", " ")
    monkeypatch.setenv("LOCAL_MODEL_BASE_URL", " ")
    with pytest.raises(pytest.skip.Exception):
        provider.get_judge()


@pytest.mark.parametrize(
    "url",
    [
        "https://localhost:11434",
        "http://localhost.example:11434",
        "http://192.0.2.1:11434",
        "http://user:password@localhost:11434",
        "http://localhost:11434?token=synthetic",
        "http://localhost:11434#fragment",
    ],
)
def test_local_judge_rejects_remote_or_credentialed_urls(monkeypatch, url):
    monkeypatch.setenv("LOCAL_MODEL_BASE_URL", url)
    with pytest.raises(ValueError, match="loopback"):
        provider.get_judge()


@pytest.mark.parametrize(
    "url", ["http://localhost:11434", "http://127.0.0.1:11434", "http://[::1]:11434"]
)
def test_local_judge_uses_shared_factory(monkeypatch, fake_models, url):
    monkeypatch.setenv("LOCAL_MODEL_BASE_URL", url)
    assert provider.get_judge() is fake_models.OllamaModel.return_value
    fake_models.OllamaModel.assert_called_once_with(
        model="llama3.1:8b", base_url=url, temperature=0
    )


def test_remote_judge_requires_explicit_model(monkeypatch):
    monkeypatch.setenv("JUDGE_API_KEY", "synthetic")
    with pytest.raises(ValueError, match="JUDGE_MODEL"):
        provider.get_judge()


def _response(text):
    return httpx.Response(
        200,
        json={"content": [{"type": "thinking"}, {"type": "text", "text": text}]},
        request=httpx.Request("POST", "https://example.com"),
    )


def test_remote_judge_preserves_model_and_uses_gateway(monkeypatch, remote_judge):
    post = Mock(return_value=_response("synthetic answer"))
    monkeypatch.setattr(httpx, "post", post)
    assert remote_judge.generate("synthetic prompt") == "synthetic answer"
    assert remote_judge.get_model_name() == "synthetic-model"
    assert remote_judge.load_model() is remote_judge
    args, kwargs = post.call_args
    assert "/anthropic/v1/messages" in args[0]
    assert args[0].startswith("https://gateway.ai.cloudflare.com/")
    assert kwargs["headers"]["x-api-key"] == "synthetic"
    assert kwargs["json"]["model"] == "synthetic-model"
    assert kwargs["timeout"] == 30


class Score(BaseModel):
    score: float


def test_remote_judge_validates_requested_schema(monkeypatch, remote_judge):
    monkeypatch.setattr(httpx, "post", Mock(return_value=_response('{"score":0.75}')))
    assert remote_judge.generate("synthetic prompt", Score) == Score(score=0.75)


@pytest.mark.parametrize("text", ["", "not JSON"])
def test_remote_judge_does_not_hide_invalid_responses(monkeypatch, remote_judge, text):
    monkeypatch.setattr(httpx, "post", Mock(return_value=_response(text)))
    with pytest.raises(ValueError):
        remote_judge.generate("synthetic prompt", Score)


@pytest.mark.asyncio
async def test_async_judge_uses_same_request_contract(monkeypatch, remote_judge):
    client = AsyncMock()
    client.post.return_value = _response('{"score":0.5}')
    context = AsyncMock()
    context.__aenter__.return_value = client
    monkeypatch.setattr(httpx, "AsyncClient", Mock(return_value=context))
    assert await remote_judge.a_generate("synthetic prompt", Score) == Score(score=0.5)
    assert client.post.call_args.kwargs["json"]["model"] == "synthetic-model"


def _load_suite(name):
    path = Path(provider.__file__).with_name(name + ".py")
    spec = importlib.util.spec_from_file_location("synthetic_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_retrieval_cases_are_discovered_and_failed_scores_propagate(remote_judge):
    module = _load_suite("test_retrieval_decision")
    cases = module.test_retrieval_decision_is_reasonable.pytestmark[0].args[1]
    assert len(cases) == 30
    with pytest.raises(AssertionError, match="synthetic failed score"):
        module.test_retrieval_decision_is_reasonable(cases[0], Mock(), remote_judge)


def test_query_quality_has_real_parametrization(remote_judge):
    module = _load_suite("test_query_quality")
    cases = module.test_retrieve_query_would_find_the_memory.pytestmark[0].args[1]
    assert cases
    assert all(case["should_retrieve"] for case in cases)
    with pytest.raises(AssertionError, match="synthetic failed score"):
        module.test_retrieve_query_would_find_the_memory(cases[0], Mock())
