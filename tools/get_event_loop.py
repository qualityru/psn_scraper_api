import asyncio


def get_event_loop():
    """
    Возвращает текущий цикл событий asyncio.
    Если цикла нет, создаёт новый.
    """
    try:
        # Попытка получить текущий работающий цикл
        return asyncio.get_running_loop()
    except RuntimeError:
        # Если цикла нет, создаём новый
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop


loop = get_event_loop()


async def run_in_thread(func, *args, **kwargs):
    return await loop.run_in_executor(None, lambda: func(*args, **kwargs))
