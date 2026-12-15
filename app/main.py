import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine
from app.routers.services import router as services_router
from app.workers.monitor_worker import auto_monitoring


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Task started")
    task = asyncio.create_task(auto_monitoring())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            print("Task stopped")
        finally:
            await engine.dispose()


app = FastAPI(title="ServiceOps Platform API", lifespan=lifespan)

app.include_router(services_router)


@app.get("/health")
async def get_health_status():
    return {"status": "ok"}
