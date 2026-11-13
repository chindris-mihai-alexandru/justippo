"""Coverage boost batch 24 — workers_ai and document processing edge cases."""

from __future__ import annotations

import asyncio
import os
from datetime import date
from unittest.mock import MagicMock, patch

import httpx
import pytest

from app.integrations.llm import workers_ai_adapter as wai
from tests.unit.d1_fakes import InMemoryKVBinding



class TestWorkersAiNeuronBudget:
    async def test_reserve_no_kv_allows(self) -> None:
        allowed, down = await wai._check_and_reserve_neurons("some-model", None)
        assert allowed is True
        assert down is None

    async def test_reserve_under_budget(self) -> None:
        key = f"{wai._NEURON_BUDGET_KV_KEY_PREFIX}{date.today().isoformat()}"
        kv = InMemoryKVBinding({key: "100"})
        allowed, down = await wai._check_and_reserve_neurons("some-model", kv)
        assert allowed is True
        assert down is None

    async def test_reserve_over_budget_downgrades_to_fast(self) -> None:
        near = str(wai._DAILY_NEURON_BUDGET - wai._NEURON_ESTIMATES.get(wai._MODEL_FAST, 150) - 10)
        key = f"{wai._NEURON_BUDGET_KV_KEY_PREFIX}{date.today().isoformat()}"
        kv = InMemoryKVBinding({key: near})
        allowed, down = await wai._check_and_reserve_neurons("some-big-model", kv)
        assert allowed is True
        assert down == wai._MODEL_FAST

    async def test_reserve_over_budget_blocks(self) -> None:
        key = f"{wai._NEURON_BUDGET_KV_KEY_PREFIX}{date.today().isoformat()}"
        kv = InMemoryKVBinding({key: str(wai._DAILY_NEURON_BUDGET)})
        allowed, down = await wai._check_and_reserve_neurons(wai._MODEL_FAST, kv)
        assert allowed is False
        assert down is None

    async def test_record_usage_writes_to_kv(self) -> None:
        kv = InMemoryKVBinding()
        await wai._record_neuron_usage("some-model", kv)
        assert len(kv.put_calls) == 1
        key, value, _ = kv.put_calls[0]
        assert key.startswith(wai._NEURON_BUDGET_KV_KEY_PREFIX)
        assert int(value) == wai._NEURON_ESTIMATES.get("some-model", 400)

    async def test_record_usage_no_kv_noop(self) -> None:
        await wai._record_neuron_usage("some-model", None)

    async def test_get_neuron_budget_kv_via_settings(self) -> None:
        kv = InMemoryKVBinding()
        with patch("app.core.config.settings") as mock_settings:
            mock_settings.NEURON_BUDGET_KV = kv
            result = wai._get_neuron_budget_kv()
        assert result is kv



