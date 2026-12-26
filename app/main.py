import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine
from app.logging_config import setup_logging
from app.routers.services import router as services_router
from app.workers.monitor_worker import auto_monitoring

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    task = asyncio.create_task(auto_monitoring())
    logger.info("Monitoring worker started")
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            logger.info("Monitoring worker stopped")
        finally:
            await engine.dispose()


app = FastAPI(title="ServiceOps Platform API", lifespan=lifespan)

app.include_router(services_router)


@app.get("/health")
async def get_health_status():
    return {"status": "ok"}
