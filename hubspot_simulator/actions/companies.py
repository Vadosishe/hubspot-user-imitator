import random
import logging
import config
from utils.human_behavior import human_sleep, human_scroll, human_click
from utils.selectors import COMPANY_ROW

logger = logging.getLogger(__name__)


def _companies_url():
    return f"{config.HUBSPOT_BASE_URL}/contacts/{config.HUBSPOT_PORTAL_ID}/companies"


async def view_companies(page):
    """Навигация по списку компаний и случайная прокрутка."""
    logger.info("Переход к списку компаний.")
    
    await page.goto(_companies_url(), wait_until="domcontentloaded")
    await human_sleep(short=False)
    
    await human_scroll(page)
    await human_sleep(short=True)
    
    # С вероятностью 25 % откроем случайную компанию
    if random.random() < 0.25:
        await open_company(page)


async def open_company(page):
    """Открытие случайной компании из списка."""
    logger.info("Открытие случайной компании.")
    
    try:
        await page.wait_for_selector(COMPANY_ROW, timeout=15000)
        companies = await page.locator(COMPANY_ROW).all()
        
        if companies:
            target_company = random.choice(companies)
            link = target_company.locator("a").first
            if await link.is_visible():
                await human_click(page, link)
                await human_sleep(short=False)
                
                # Изучаем историю активности компании
                await human_scroll(page, scroll_amount=500)
                await human_sleep(short=True)
        else:
            logger.warning("Список компаний загружен, но строки не найдены.")
    except Exception as e:
        logger.error(f"Не удалось открыть компанию: {e}")
