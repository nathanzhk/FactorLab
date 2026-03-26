import pytest
from httpx import AsyncClient


class TestGetStrategyHistory:
    async def test_returns_empty_list(self, client: AsyncClient):
        resp = await client.get("/api/strategy/history")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_pagination_params(self, client: AsyncClient):
        resp = await client.get("/api/strategy/history?limit=5&offset=0")
        assert resp.status_code == 200


class TestGetStrategyById:
    async def test_not_found(self, client: AsyncClient):
        resp = await client.get("/api/strategy/999")
        assert resp.status_code == 404
