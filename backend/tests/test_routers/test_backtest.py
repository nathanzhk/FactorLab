import pytest
from httpx import AsyncClient


class TestGetBacktestById:
    async def test_not_found(self, client: AsyncClient):
        resp = await client.get("/api/backtest/999")
        assert resp.status_code == 404
