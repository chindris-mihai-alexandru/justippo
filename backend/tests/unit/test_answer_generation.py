"""Provider-agnostic answer model metadata tests."""

from unittest.mock import patch

from app.integrations.llm.answer_generation import active_model_info


def test_active_model_info_reports_apertus_runtime() -> None:
    with (
        patch("app.integrations.llm.answer_generation._provider", return_value="huggingface"),
        patch(
            "app.integrations.llm.apertus_adapter.model_name",
            return_value="swiss-ai/apertus-8b-instruct",
        ),
    ):
        info = active_model_info()

    assert info is not None
    assert info.display_name == "Apertus 8B"
    assert info.provider_display == "Public AI"


def test_active_model_info_reports_workers_ai_runtime() -> None:
    with (
        patch("app.integrations.llm.answer_generation._provider", return_value="workers-ai"),
        patch(
            "app.integrations.llm.workers_ai_adapter.model_name",
            return_value="@cf/meta/llama-4-scout-17b-16e-instruct",
        ),
    ):
        info = active_model_info()

    assert info is not None
    assert info.display_name == "Llama 4 Scout"
    assert info.provider_display == "Cloudflare Workers AI"


def test_active_model_info_does_not_claim_disabled_model() -> None:
    with (
        patch("app.integrations.llm.answer_generation._provider", return_value="workers-ai"),
        patch("app.integrations.llm.workers_ai_adapter.model_name", return_value=None),
    ):
        assert active_model_info() is None
