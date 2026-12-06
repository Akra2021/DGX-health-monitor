from __future__ import annotations

import logging
from datetime import UTC, datetime

import httpx
from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import JSONResponse

from ..models.dgx_state import DgxState, DgxStateResponse, DgxStateSummary, SystemStatus
from ..services.dgx_client import DgxClient

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/dgx", tags=["DGX"])


@router.get("/state", response_model=DgxStateResponse)
async def get_all_state() -> DgxStateResponse:
    client = DgxClient()
    settings = client._settings

    errors: list[str] = []
    dgx1: DgxState | None = None
    dgx2: DgxState | None = None

    try:
        dgx1 = await client.fetch_state("dgx1", settings.dgx1_host, settings.dgx1_port)
    except (httpx.HTTPError, TimeoutError) as e:
        logger.error(f"Failed to fetch dgx1: {e}")
        errors.append(f"dgx1: {e!s}")

    try:
        dgx2 = await client.fetch_state("dgx2", settings.dgx2_host, settings.dgx2_port)
    except (httpx.HTTPError, TimeoutError) as e:
        logger.error(f"Failed to fetch dgx2: {e}")
        errors.append(f"dgx2: {e!s}")

    states: dict[str, SystemStatus] = {}
    if dgx1:
        states["dgx1"] = dgx1.system_status
    if dgx2:
        states["dgx2"] = dgx2.system_status

    online = sum(1 for s in states.values() if s == SystemStatus.OPERATIONAL)
    offline = sum(1 for s in states.values() if s in (SystemStatus.CRITICAL, SystemStatus.UNKNOWN))

    summary = DgxStateSummary(
        total=len(states),
        online=online,
        offline=offline,
        states={k: v for k, v in states.items()},
    )

    return DgxStateResponse(
        dgx1=dgx1,
        dgx2=dgx2,
        summary=summary,
        timestamp=datetime.now(UTC),
        errors=errors,
    )


@router.get("/state/{name}", response_model=DgxState)
async def get_dgx_state(name: str) -> DgxState:
    if name not in ("dgx1", "dgx2"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="name must be dgx1 or dgx2")

    client = DgxClient()
    settings = client._settings

    try:
        if name == "dgx1":
            return await client.fetch_state("dgx1", settings.dgx1_host, settings.dgx1_port)
        return await client.fetch_state("dgx2", settings.dgx2_host, settings.dgx2_port)
    except Exception as e:
        logger.error(f"Failed to fetch {name}: {e}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e)) from e


@router.get("/state/{name}/gpu", response_model=list)
async def get_dgx_gpu_state(name: str, gpu_index: int | None = Query(default=None, ge=0, le=7)) -> list:
    if name not in ("dgx1", "dgx2"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="name must be dgx1 or dgx2")

    client = DgxClient()
    settings = client._settings

    try:
        if name == "dgx1":
            state = await client.fetch_state("dgx1", settings.dgx1_host, settings.dgx1_port)
        else:
            state = await client.fetch_state("dgx2", settings.dgx2_host, settings.dgx2_port)

        if gpu_index is not None:
            if gpu_index >= len(state.gpus):
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"GPU {gpu_index} not found")
            return [state.gpus[gpu_index].model_dump()]
        return [gpu.model_dump() for gpu in state.gpus]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch GPU state from {name}: {e}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e)) from e


@router.get("/health")
async def health_check() -> JSONResponse:
    return JSONResponse(content={"status": "ok"}, status_code=status.HTTP_200_OK)
