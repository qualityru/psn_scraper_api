import asyncio
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from tools import scraper
from tools.scraper import REGION

router = APIRouter(prefix="/store", tags=["Playstation Store"])


async def run_in_thread(func, *args, **kwargs):
    """Пробрасываем синхронную функцию в тред, чтобы не блокировать event-loop."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, lambda: func(*args, **kwargs))


@router.get("/list_games")
async def get_list_games(
    page: int = Query(default=1, ge=1),
    region: REGION = Query(default=REGION.TURKEY_ENGLISH),
):
    """
    Получение списка игр из PlayStation Store постранично.
    """

    try:
        logger.info(f"Запрос игр: region={region.value}, page={page}")

        games, current_page, last_page = await run_in_thread(
            scraper.list_games,
            page=page,
            region=region,
        )

        async def fetch_info(game):
            concept_id = game["id"]
            logger.debug(f"Загрузка информации об игре {concept_id}")
            await asyncio.sleep(0.1)
            # info = await run_in_thread(
            #     scraper.retrieve_game,
            #     concept_id=concept_id,
            #     region=region,
            # )

            # return concept_id, info

            try:
                logger.debug(f"Загрузка информации об игре {concept_id}")

                info = await run_in_thread(
                    scraper.retrieve_game,
                    concept_id=concept_id,
                    region=region,
                )

                return concept_id, info

            except Exception as e:
                logger.error(f"Ошибка получения info для игры {concept_id}: {e}")
                return concept_id, None

        tasks = [fetch_info(game) for game in games]
        results = await asyncio.gather(*tasks)

        info_map = {cid: info for cid, info in results}
        for game in games:
            game["info"] = info_map.get(game["id"])

        return {
            "page": current_page,
            "last_page": last_page,
            "len_games": len(games),
            "games": games,
        }

    except Exception as e:
        logger.exception(f"Ошибка при получении списка игр: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get_game")
async def get_game(
    concept_id: int = Query(default=10014084, ge=1),
    region: REGION = Query(default=REGION.TURKEY_ENGLISH),
):
    """
    Получение цены игры из PlayStation Store.
    """

    try:
        logger.info(f"Запрос игр: region={region.value}, page={concept_id}")

        game = await run_in_thread(
            scraper.retrieve_game, concept_id=concept_id, region=region
        )

        return game

    except Exception as e:
        logger.error(f"Ошибка при получении списка игр: {e}")
        raise HTTPException(status_code=500, detail=str(e))
