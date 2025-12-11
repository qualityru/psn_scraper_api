import asyncio
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, Query
from loguru import logger
from sqlalchemy import Float, and_, asc, cast, desc

from api.store.schemas import (GameSchema, GameSort, GamesSchema, Order,
                               PaginatedGamesSchema, Platform)
from storage.db.interface import db
from storage.db.models.games import Game, GamePrice
from tools import scraper
from tools.scraper import REGION

router = APIRouter(prefix="/store", tags=["Playstation Store"])


@router.get("/games", response_model=PaginatedGamesSchema)
async def get_games(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    sort_by: GameSort = Query(GameSort.release_date),
    order: Order = Query(Order.desc),
):
    offset = (page - 1) * page_size
    filters = {}

    try:
        result = await db.get_rows(
            model=Game,
            filter=filters if filters else None,
            order_by=sort_by.value if sort_by.value else None,
            order_direction=order.lower(),
            offset=offset,
            limit=page_size,
            load_relations=(Game.prices,),
        )

        total = await db.get_rows_count(
            model=Game,
            filter=filters if filters else None,
        )
        total = int(total)
        pages = (total + page_size - 1) // page_size

        return {
            "page": page,
            "page_size": page_size,
            "total": total,
            "pages": pages,
            "items": result,
        }
    except Exception as e:
        logger.exception(f"Ошибка при загрузке списка игр: {e}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")


@router.get("/games/search", response_model=GamesSchema)
async def search_games_by_title(
    title: str = Query(..., min_length=1),
):
    try:
        filters = Game.title.ilike(f"{title}%")
        result = await db.get_rows(
            model=Game,
            filter=filters,
            order_by="title",
            order_direction="asc",
            load_relations=(Game.prices,),
        )
        if not result:
            raise HTTPException(
                status_code=404, detail="Игры с таким названием не найдены"
            )

        return {
            "items": result,
        }
    except Exception as e:
        logger.exception(f"Ошибка при поиске игр по названию: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при поиске игр по названию")
