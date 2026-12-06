from __future__ import annotations

from httpx import ASGITransport, AsyncClient

from dgx_health_widget.app import app


async def test_root():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "DGX Health Widget API"
        assert data["version"] == "0.1.0"
        assert data["docs"] == "/docs"


async def test_health_all():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/dgx/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


async def test_state_all():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/dgx/state")
        assert response.status_code == 200
        data = response.json()
        assert data["dgx1"] is not None
        assert data["dgx2"] is not None
        assert data["dgx1"]["hostname"] == "dgx1"
        assert data["dgx2"]["hostname"] == "dgx2"
        assert data["summary"]["total"] == 2
        assert data["summary"]["online"] == 2
        assert data["summary"]["offline"] == 0


async def test_state_by_name():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/dgx/state/dgx1")
        assert response.status_code == 200
        data = response.json()
        assert data["hostname"] == "dgx1"
        assert data["system_status"] == "operational"
        assert data["power_state"] == "on"


async def test_state_by_name_invalid():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/dgx/state/dgx99")
        assert response.status_code == 400
        data = response.json()
        assert "dgx1 or dgx2" in data["detail"]


async def test_gpu_info():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/dgx/state/dgx1/gpu")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 8
        for gpu in data:
            assert "index" in gpu
            assert "name" in gpu
            assert gpu["power_draw_w"] < 400
