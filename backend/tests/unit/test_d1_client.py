"""
Unit tests for D1Client — Cloudflare D1 binding wrapper.

Coverage:
- from_scope() returns None when scope has no env
- from_scope() returns None when env has no DB attribute
- from_scope() returns D1Client when env.DB is present
- execute() returns True on success (no params)
- execute() returns True on success (with params)
- execute() returns False on exception (graceful degradation)
- execute() does not call bind() when no params provided
- fetch_one() returns dict on success
- fetch_one() returns None when result is falsy
- fetch_one() returns None on exception (graceful degradation)
- fetch_one() works with params
- fetch_one() does not call bind() when no params provided
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.db.d1_client import D1Client


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_binding(
    *,
    execute_raises: Exception | None = None,
    fetch_result: Any = None,
    fetch_raises: Exception | None = None,
) -> MagicMock:
    """Build a mock D1 binding (JS-like object with prepare/bind/run/first)."""
    binding = MagicMock()
    stmt = MagicMock()

    # prepare().bind(*args) returns the same stmt for chaining
    binding.prepare.return_value = stmt
    stmt.bind.return_value = stmt

    if execute_raises:
        stmt.run = AsyncMock(side_effect=execute_raises)
    else:
        stmt.run = AsyncMock(return_value=None)

    if fetch_raises:
        stmt.first = AsyncMock(side_effect=fetch_raises)
    else:
        stmt.first = AsyncMock(return_value=fetch_result)

    return binding


# ---------------------------------------------------------------------------
# from_scope
# ---------------------------------------------------------------------------


class TestFromScope:
    def test_returns_none_when_no_env_key(self) -> None:
        scope: dict[str, Any] = {}
        assert D1Client.from_scope(scope) is None

    def test_returns_none_when_env_is_none(self) -> None:
        scope: dict[str, Any] = {"env": None}
        assert D1Client.from_scope(scope) is None

    def test_returns_none_when_env_has_no_db(self) -> None:
        env = MagicMock(spec=[])  # no DB attribute
        scope: dict[str, Any] = {"env": env}
        assert D1Client.from_scope(scope) is None

    def test_returns_d1client_when_env_has_db(self) -> None:
        binding = _make_binding()
        env = MagicMock()
        env.DB = binding
        scope: dict[str, Any] = {"env": env}
        client = D1Client.from_scope(scope)
        assert isinstance(client, D1Client)


# ---------------------------------------------------------------------------
# execute
# ---------------------------------------------------------------------------


class TestExecute:
    @pytest.mark.asyncio
    async def test_returns_true_on_success_no_params(self) -> None:
        binding = _make_binding()
        client = D1Client(binding)
        result = await client.execute("INSERT INTO audit_log VALUES (?)")
        assert result is True
        binding.prepare.assert_called_once_with("INSERT INTO audit_log VALUES (?)")
        binding.prepare.return_value.run.assert_called_once()

    @pytest.mark.asyncio
    async def test_returns_true_on_success_with_params(self) -> None:
        binding = _make_binding()
        client = D1Client(binding)
        result = await client.execute(
            "INSERT INTO audit_log (id, method) VALUES (?, ?)", ["abc", "POST"]
        )
        assert result is True
        stmt = binding.prepare.return_value
        stmt.bind.assert_called_once_with("abc", "POST")
        stmt.bind.return_value.run.assert_called_once()

    @pytest.mark.asyncio
    async def test_returns_false_on_exception(self) -> None:
        binding = _make_binding(execute_raises=RuntimeError("D1 unavailable"))
        client = D1Client(binding)
        result = await client.execute("INSERT INTO t VALUES (?)")
        assert result is False

    @pytest.mark.asyncio
    async def test_does_not_raise_on_exception(self) -> None:
        """execute() must never propagate exceptions — graceful degradation."""
        binding = _make_binding(execute_raises=Exception("connection reset"))
        client = D1Client(binding)
        result = await client.execute("INSERT INTO t VALUES (?)")
        assert result is False

    @pytest.mark.asyncio
    async def test_no_bind_called_when_no_params(self) -> None:
        binding = _make_binding()
        client = D1Client(binding)
        await client.execute("DELETE FROM t")
        binding.prepare.return_value.bind.assert_not_called()

    @pytest.mark.asyncio
    async def test_no_bind_called_when_params_is_none(self) -> None:
        binding = _make_binding()
        client = D1Client(binding)
        await client.execute("DELETE FROM t", None)
        binding.prepare.return_value.bind.assert_not_called()


# ---------------------------------------------------------------------------
# fetch_one
# ---------------------------------------------------------------------------


class TestFetchOne:
    @pytest.mark.asyncio
    async def test_returns_dict_on_success(self) -> None:
        row = {"id": "abc", "method": "POST", "status_code": 200}
        binding = _make_binding(fetch_result=row)
        client = D1Client(binding)
        result = await client.fetch_one(
            "SELECT * FROM audit_log WHERE id = ?", ["abc"]
        )
        assert result == row

    @pytest.mark.asyncio
    async def test_returns_none_when_no_row(self) -> None:
        binding = _make_binding(fetch_result=None)
        client = D1Client(binding)
        result = await client.fetch_one(
            "SELECT * FROM audit_log WHERE id = ?", ["missing"]
        )
        assert result is None

    @pytest.mark.asyncio
    async def test_returns_none_on_exception(self) -> None:
        binding = _make_binding(fetch_raises=RuntimeError("D1 gone"))
        client = D1Client(binding)
        result = await client.fetch_one("SELECT * FROM t")
        assert result is None

    @pytest.mark.asyncio
    async def test_does_not_raise_on_exception(self) -> None:
        binding = _make_binding(fetch_raises=Exception("timeout"))
        client = D1Client(binding)
        result = await client.fetch_one("SELECT * FROM t")
        assert result is None

    @pytest.mark.asyncio
    async def test_no_bind_called_when_no_params(self) -> None:
        binding = _make_binding(fetch_result={"count": 5})
        client = D1Client(binding)
        await client.fetch_one("SELECT COUNT(*) FROM t")
        binding.prepare.return_value.bind.assert_not_called()

    @pytest.mark.asyncio
    async def test_with_params_calls_bind(self) -> None:
        row = {"id": "1"}
        binding = _make_binding(fetch_result=row)
        client = D1Client(binding)
        await client.fetch_one("SELECT * FROM t WHERE id = ?", ["1"])
        binding.prepare.return_value.bind.assert_called_once_with("1")

    @pytest.mark.asyncio
    async def test_multiple_params_unpacked(self) -> None:
        row = {"id": "x", "method": "GET"}
        binding = _make_binding(fetch_result=row)
        client = D1Client(binding)
        await client.fetch_one(
            "SELECT * FROM t WHERE id = ? AND method = ?", ["x", "GET"]
        )
        binding.prepare.return_value.bind.assert_called_once_with("x", "GET")
