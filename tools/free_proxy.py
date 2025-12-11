import asyncio
from random import choice

import aiohttp
from froxy import Froxy
from loguru import logger
from pyfreeproxies import FreeProxies


class ProxyChecker:
    _instance = None
    _available_proxies = []

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    async def update_proxies(cls, url: str = "https://store.playstation.com"):
        proxy_generator = FreeProxies()
        proxies = proxy_generator.get_http_proxies()

        froxy = Froxy()
        for p in froxy.http():
            proxies.append(f"{p[0]}:{p[1]}")

        async def _check_proxy(proxy):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        url, proxy=f"http://{proxy}", timeout=5
                    ) as response:
                        return response.status == 200
            except Exception:
                return False

        tasks = [_check_proxy(proxy) for proxy in proxies]
        results = await asyncio.gather(*tasks)
        cls._available_proxies = [
            proxy for proxy, valid in zip(proxies, results) if valid
        ]
        logger.debug(
            f"Обновление завершено. Найдено {len(cls._available_proxies)} рабочих прокси."
        )

    @classmethod
    async def start_updating_proxies(cls, interval: int = 60):
        while True:
            try:
                await cls.update_proxies()
            except Exception as e:
                logger.debug(f"Ошибка при обновлении прокси: {e}")
            await asyncio.sleep(interval)

    @classmethod
    def get_random_proxy(cls) -> str:
        if not cls._available_proxies:
            raise RuntimeError(
                "Нет доступных прокси. Сначала вызовите update_proxies()."
            )
        return choice(cls._available_proxies)
