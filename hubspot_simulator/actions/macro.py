"""
Действие: воспроизведение случайного макроса.
Интеграция макросов в поведенческий движок.
"""
import os
import random
import logging
import config
from macro_player import play_macro

logger = logging.getLogger(__name__)


def list_macros() -> list[str]:
    """Возвращает список доступных макросов."""
    if not os.path.exists(config.MACRO_DIR):
        return []
    return [
        f for f in os.listdir(config.MACRO_DIR)
        if f.endswith(".json")
    ]


async def play_random_macro(page):
    """Воспроизводит случайный макрос из директории macros/."""
    macros = list_macros()
    if not macros:
        logger.info("Нет доступных макросов для воспроизведения.")
        return
    
    macro_file = random.choice(macros)
    macro_path = str(config.MACRO_DIR / macro_file)
    logger.info(f"Воспроизведение макроса: {macro_file}")
    await play_macro(page, macro_path)
