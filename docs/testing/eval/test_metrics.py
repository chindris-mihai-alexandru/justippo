"""Deterministic retrieval metrics and health-probe regression tests."""

import math
from unittest.mock import Mock

import pytest
from docs.testing.eval.run_eval import _check_backend_health, mrr, ndcg_at_k, recall_at_k


@pytest.mark.parametrize(
    ("retrieved", "relevant", "k", "expected"),
    [
        ([], {"a"}, 3, 0.0),
        (["a"], set(), 3, 0.0),
        (["a", "b"], {"a", "b"}, 2, 1.0),
        (["a", "a"], {"a", "b"}, 2, 0.5),
        (["x", "a"], {"a"}, 1, 0.0),
        (["a", "b"], {"a"}, 0, 0.0),
        (["a", "b"], {"a"}, -1, 0.0),
    ],
)
def test_recall(retrieved, relevant, k, expected):
    assert recall_at_k(retrieved, relevant, k) == expected


@pytest.mark.parametrize(
    ("retrieved", "relevant", "expected"),
    [([], {"a"}, 0.0), (["a"], set(), 0.0), (["x", "a"], {"a"}, 0.5)],
)
def test_reciprocal_rank(retrieved, relevant, expected):
    assert mrr(retrieved, relevant) == expected


@pytest.mark.parametrize(
    ("retrieved", "relevant", "k", "expected"),
    [
        ([], {"a"}, 3, 0.0),
        (["a"], set(), 3, 0.0),
        (["a", "b"], {"a", "b"}, 2, 1.0),
        (["a", "a", "a"], {"a"}, 3, 1.0),
        (["a", "a", "b"], {"a", "b"}, 3, 1.5 / (1 + 1 / math.log2(3))),
        (["x", "a"], {"a"}, 2, 1 / math.log2(3)),
        (["a"], {"a"}, 0, 0.0),
        (["a", "b"], {"a"}, -1, 0.0),
    ],
)
def test_normalized_discounted_gain(retrieved, relevant, k, expected):
    assert ndcg_at_k(retrieved, relevant, k) == pytest.approx(expected)


def test_health_probe_recovers_without_sleeping_after_success(monkeypatch):
    import requests

    request = Mock(side_effect=[requests.ConnectionError(), Mock(status_code=200)])
    sleep = Mock()
    monkeypatch.setattr(requests, "get", request)
    monkeypatch.setattr("time.sleep", sleep)
    assert _check_backend_health("http://localhost:8000", attempts=3, delay=0.1)
    assert request.call_count == 2
    sleep.assert_called_once_with(0.1)


def test_health_probe_exhausts_attempts(monkeypatch):
    import requests

    request = Mock(return_value=Mock(status_code=503))
    sleep = Mock()
    monkeypatch.setattr(requests, "get", request)
    monkeypatch.setattr("time.sleep", sleep)
    assert not _check_backend_health("http://localhost:8000", attempts=3, delay=0.1)
    assert request.call_count == 3
    assert sleep.call_count == 2
