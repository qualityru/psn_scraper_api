import asyncio
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from api import api_app
from tools.free_proxy import ProxyChecker
from workers.playstation_store_worker import PlaystationStoreWorker


@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(ProxyChecker.start_updating_proxies(interval=60))

    await asyncio.sleep(10)
    worker = PlaystationStoreWorker()
    logger.info("▶️ Запуск фонового воркера PlaystationStoreWorker")
    worker_task = asyncio.create_task(worker.run())

    yield
    logger.info("⏹ Остановка фонового воркера")
    worker.stop = True
    await worker_task


app = FastAPI(lifespan=lifespan)

app.mount("/api", api_app, "API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Authorization"],
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8015)
