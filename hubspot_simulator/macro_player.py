"""
Воспроизведение записанных макросов с человеческими задержками.
"""
import asyncio
import json
import logging
import random
from utils.human_behavior import human_sleep, human_click, human_move_mouse

logger = logging.getLogger(__name__)


async def play_macro(page, macro_path: str):
    """
    Воспроизводит макрос из JSON-файла.
    
    Каждое действие выполняется с небольшой случайной задержкой,
    чтобы имитировать реальное поведение.
    """
    with open(macro_path, "r", encoding="utf-8") as f:
        actions = json.load(f)
    
    logger.info(f"▶ Воспроизведение макроса: {macro_path} ({len(actions)} действий)")
    
    for i, act in enumerate(actions):
        action_type = act.get("action", "")
        
        try:
            if action_type == "wait":
                # Воспроизводим паузу (но с некоторой случайностью)
                ms = act.get("ms", 1000)
                jitter = random.uniform(0.8, 1.3)
                await asyncio.sleep((ms / 1000) * jitter)
                
            elif action_type == "goto":
                url = act.get("url", "")
                if url and not url.startswith("about:"):
                    logger.info(f"  🌐 Переход: {url[:80]}")
                    await page.goto(url, wait_until="domcontentloaded")
                    await human_sleep(short=True)
                    
            elif action_type == "click":
                selector = act.get("selector", "")
                x = act.get("x")
                y = act.get("y")
                
                # Пробуем по селектору
                if selector:
                    try:
                        locator = page.locator(selector).first
                        if await locator.is_visible(timeout=3000):
                            await human_click(page, locator)
                            logger.info(f"  🖱 Клик: {selector}")
                        elif x and y:
                            await human_move_mouse(page, x, y)
                            await page.mouse.click(x, y)
                            logger.info(f"  🖱 Клик по координатам: ({x}, {y})")
                    except:
                        if x and y:
                            await human_move_mouse(page, x, y)
                            await page.mouse.click(x, y)
                            logger.info(f"  🖱 Клик по координатам: ({x}, {y})")
                
                await asyncio.sleep(random.uniform(0.3, 1.0))
                
            elif action_type == "type":
                selector = act.get("selector", "")
                text = act.get("text", "")
                
                if selector and text:
                    try:
                        locator = page.locator(selector).first
                        if await locator.is_visible(timeout=3000):
                            await human_click(page, locator)
                            await page.keyboard.press("Control+A")
                            await page.keyboard.type(
                                text, delay=random.randint(50, 120)
                            )
                            logger.info(f"  ⌨ Ввод в {selector}: «{text[:30]}»")
                    except Exception as e:
                        logger.warning(f"  Не удалось ввести текст: {e}")
                
                await asyncio.sleep(random.uniform(0.2, 0.5))
                
            else:
                logger.debug(f"  Неизвестное действие: {action_type}")
                
        except Exception as e:
            logger.warning(f"  Ошибка на шаге {i}: {e} (пропускаем)")
    
    logger.info("✔ Макрос воспроизведён.")
