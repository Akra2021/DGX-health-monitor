from __future__ import annotations

import logging
import asyncio
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .routers.spark import state
from .routers.advanced import router as advanced_router
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers.dgx import router as dgx_router
from .routers.spark import router as spark_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("DGX Health Backend starting up")
    async def collect():
        while True:
            try: await state()
            except Exception: logger.exception("Telemetry collection failed")
            await asyncio.sleep(3)
    task=asyncio.create_task(collect())
    try: yield
    finally:
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)
    logger.info("DGX Health Backend shutting down")


def create_app() -> FastAPI:
    app = FastAPI(
        title="DGX Health Widget API",
        description="Backend API for monitoring NVIDIA DGX systems",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(dgx_router)
    app.include_router(spark_router)
    app.include_router(advanced_router)

    dist=Path(__file__).resolve().parents[2]/"frontend"/"dist"
    if (dist/"assets").is_dir(): app.mount("/assets",StaticFiles(directory=dist/"assets"),name="assets")

    @app.get("/")
    async def root():
        if (dist/"index.html").is_file(): return FileResponse(dist/"index.html")
        return {"message": "DGX Health Widget API", "version": "0.1.0", "docs": "/docs"}

    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run("dgx_health_widget.app:app", host="0.0.0.0", port=8000, reload=True)
