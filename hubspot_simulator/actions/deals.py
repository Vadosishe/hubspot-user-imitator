import asyncio
import random
import logging
import config
from utils.human_behavior import human_sleep, human_scroll, human_click
from utils.selectors import DEALS_BOARD_CARD, DEAL_STAGE_SELECT, DEAL_AMOUNT_FIELD

logger = logging.getLogger(__name__)


def _deals_url():
    return f"{config.HUBSPOT_BASE_URL}/contacts/{config.HUBSPOT_PORTAL_ID}/deals"


async def view_deal_list(page):
    """Переход к списку сделок и случайная прокрутка."""
    logger.info("Переход к списку сделок.")
    
    await page.goto(_deals_url(), wait_until="domcontentloaded")
    await human_sleep(short=False)
    
    # Имитация чтения доски сделок
    await human_scroll(page)
    await human_sleep(short=True)

    # Вероятность 50 % открыть случайную сделку
    if random.random() < 0.5:
        await open_deal(page)


async def open_deal(page):
    """Клик по случайной сделке и её просмотр."""
    logger.info("Открытие случайной сделки.")
    
    try:
        await page.wait_for_selector(DEALS_BOARD_CARD, timeout=15000)
        deals = await page.locator(DEALS_BOARD_CARD).all()
        
        if deals:
            target_deal = random.choice(deals)
            await human_click(page, target_deal)
            await human_sleep(short=False)
            
            # Прокрутка через timeline сделки
            await human_scroll(page, scroll_amount=400)
            await human_sleep(short=True)
        else:
            logger.warning("Список сделок загружен, но элементы не найдены.")
    except Exception as e:
        logger.error(f"Не удалось открыть сделку: {e}")


async def edit_deal(page):
    """Имитирует редактирование стадии или суммы сделки."""
    logger.info("Редактирование сделки.")
    await view_deal_list(page)
    await open_deal(page)
    
    try:
        if random.random() < 0.5:
            # Изменение стадии
            stage_selector = page.locator(DEAL_STAGE_SELECT).first
            if await stage_selector.is_visible():
                await human_click(page, stage_selector)
                await human_sleep(short=True)
                # Имитация выбора из выпадающего списка
                await page.keyboard.press("ArrowDown")
                await asyncio.sleep(random.uniform(0.3, 0.8))
                await page.keyboard.press("Enter")
        else:
            # Изменение суммы
            amount_selector = page.locator(DEAL_AMOUNT_FIELD).first
            if await amount_selector.is_visible():
                await human_click(page, amount_selector)
                # Выделяем всё, чтобы заменить
                await page.keyboard.press("Control+A")
                await page.keyboard.type(str(random.randint(1000, 50000)), delay=random.randint(80, 150))
                await page.keyboard.press("Tab")
        
        await human_sleep(short=True)
    except Exception as e:
        logger.error(f"Не удалось отредактировать сделку: {e}")
