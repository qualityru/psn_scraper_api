import asyncio
from datetime import datetime
from typing import Any, Dict, List

from loguru import logger

from storage.db.interface import db
from storage.db.models.games import Game, GamePrice
from tools import scraper
from tools.scraper import REGION


async def run_in_thread(func, *args, **kwargs):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: func(*args, **kwargs))


class PlaystationStoreWorker:
    def __init__(self, delay_seconds: int = 86400):
        self.delay = delay_seconds
        self.stop = False

        self.regions = [
            REGION.TURKEY_ENGLISH,
            # REGION.INDIA,
        ]

    async def run(self):
        while not self.stop:
            try:
                for region in self.regions:
                    await self.process_region(region)
            except Exception as e:
                logger.exception(f"Ошибка фонового воркера: {e}")

            await asyncio.sleep(self.delay)

    async def process_region(self, region: REGION):
        logger.info(f"🔄 Обновление ИГР региона {region.value}")

        first_page_games, current_page, last_page = await run_in_thread(
            scraper.list_games,
            page=1,
            region=region,
        )

        logger.info(f"Регион {region.value}: найдено страниц {last_page}")

        await self.process_page(first_page_games, region)

        for page in range(2, last_page + 1):
            logger.info(f"Регион {region.value}: загрузка страницы {page}/{last_page}")

            games, _, _ = await run_in_thread(
                scraper.list_games,
                page=page,
                region=region,
            )

            await self.process_page(games, region)

        logger.info(f"✅ Завершено обновление региона {region.value}")

    def parse_release_date(self, date_str: str | None) -> str | None:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            return None

    async def process_page(self, games: List[Dict], region: REGION):
        """Обработка одной страницы списка игр"""

        async def fetch_info(game):
            concept_id = game["id"]

            try:
                info = await asyncio.wait_for(
                    run_in_thread(
                        scraper.retrieve_game,
                        concept_id=concept_id,
                        region=region,
                    ),
                    timeout=60,
                )
                return concept_id, info
            except asyncio.TimeoutError:
                logger.warning(f"⏳ Timeout для игры {concept_id}")
                return concept_id, None
            except Exception as e:
                logger.error(f"❌ Ошибка info для {concept_id}: {e}")
                return concept_id, None

        results = await asyncio.gather(*[fetch_info(g) for g in games])
        info_map = {cid: info for cid, info in results}
        region_str = region.value

        for game in games:
            game["info"] = info_map.get(game["id"])

        for game_dict in games:
            concept_id = int(game_dict["id"])
            info = info_map.get(game_dict["id"])

            if not info or not info.get("editions"):
                logger.warning(f"Пропуск {concept_id}: нет info")
                continue

            game_to_db = {
                "title": game_dict["title"],
                "image": game_dict["image"],
                "url": game_dict["url"],
                "platform": info.get("platforms"),
                "release_date": self.parse_release_date(info.get("release_date")),
                "publisher": info.get("publisher"),
                "genres": info.get("genres"),
                "is_active": True,
            }

            existing = await db.get_row(Game, id=concept_id)
            if existing:
                await db.update_rows(Game, {"id": concept_id}, **game_to_db)
            else:
                await db.add_row(Game, id=concept_id, **game_to_db)

            for edition in info.get("editions", []):
                filter_price = {
                    "game_id": concept_id,
                    "region": region_str,
                    "edition_title": edition.get("title", "Standard Edition"),
                }

                price_to_db = {
                    "original_price": edition.get("original_price"),
                    "discount_price": edition.get("discount_price"),
                    "is_active": True,
                }

                existing_price = await db.get_row(GamePrice, **filter_price)

                if existing_price:
                    await db.update_rows(GamePrice, filter_price, **price_to_db)
                else:
                    await db.add_row(GamePrice, **filter_price, **price_to_db)
