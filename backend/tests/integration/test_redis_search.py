import os
from unittest.mock import Mock
from uuid import uuid4

import httpx
import pytest
from redis import Redis

from app.config import settings
from app.provider import get_provider
from app.trudvsem_provider import TrudvsemProvider
from main import app


@pytest.fixture
def search_api(client, monkeypatch):
    url = os.getenv("TEST_REDIS_URL")
    if not url:
        pytest.skip("Set TEST_REDIS_URL to run the Redis integration tests")

    run_id = uuid4().hex
    budget_key = f"integration:{run_id}:budget"
    clock = Mock(return_value=1000.0)
    monkeypatch.setattr(settings, "cache_fresh_seconds", 10)
    monkeypatch.setattr(settings, "cache_retention_seconds", 60)

    vacancy = {
        "id": "00000000-0000-4000-8000-000000000001",
        "company": {"companycode": "42", "name": "Example"},
        "job-name": "Python developer",
    }
    payload = {"status": "200", "results": {"vacancies": [{"vacancy": vacancy}]}}
    upstream = Mock(return_value=httpx.Response(200, json=payload))

    with (
        Redis.from_url(
            url, decode_responses=True, socket_connect_timeout=3, socket_timeout=3
        ) as cache,
        httpx.Client(
            base_url="https://trudvsem.test", transport=httpx.MockTransport(upstream)
        ) as http,
    ):
        assert cache.ping()

        def test_provider():
            provider = TrudvsemProvider(cache=cache, client=http, clock=clock)
            provider.request_budget_key = budget_key
            return provider

        monkeypatch.setitem(app.dependency_overrides, get_provider, test_provider)

        def search():
            return client.get("/api/v1/vacancies", params={"query": f"Python {run_id}"})

        def age_cache():
            clock.return_value += settings.cache_fresh_seconds + 1
            # Redis считает паузу по реальному времени. Снимаем только свой лимит.
            cache.delete(budget_key)

        yield search, upstream, age_cache


def test_repeated_search_uses_redis(search_api):
    search, upstream, _ = search_api
    first = search()
    assert first.status_code == 200
    assert first.json()["items"][0]["title"] == "Python developer"
    assert first.json()["is_stale"] is False
    upstream.assert_called_once()

    second = search()
    assert second.status_code == 200
    assert second.json() == first.json()
    upstream.assert_called_once()


def test_provider_failure_with_stale_cache(search_api):
    search, upstream, age_cache = search_api
    first = search()
    assert first.status_code == 200
    assert first.json()["items"][0]["title"] == "Python developer"
    assert first.json()["is_stale"] is False
    upstream.assert_called_once()

    age_cache()
    upstream.return_value = httpx.Response(503)
    result = search()
    assert result.status_code == 200
    assert result.json()["items"] == first.json()["items"]
    assert result.json()["is_stale"] is True
    assert upstream.call_count == 2


def test_provider_failure_without_cache_returns_503(search_api):
    search, upstream, _ = search_api
    upstream.return_value = httpx.Response(503)
    result = search()
    assert result.status_code == 503
    assert result.json()["error"]["code"] == "VACANCY_PROVIDER_UNAVAILABLE"
    upstream.assert_called_once()
