from fastapi import FastAPI

from api.store.routes import router as store_router

api_app = FastAPI(title="Playstation Store Scraper API")
api_app.include_router(store_router)
