import random
import logging
import config
from utils.human_behavior import human_sleep, human_scroll, human_click
from utils.selectors import CONTACT_ROW

logger = logging.getLogger(__name__)


def _contacts_url():
    return f"{config.HUBSPOT_BASE_URL}/contacts/{config.HUBSPOT_PORTAL_ID}/contacts"


async def view_contacts_list(page):
    """Переход к списку контактов и случайный просмотр."""
    logger.info("Переход к списку контактов.")
    
    await page.goto(_contacts_url(), wait_until="domcontentloaded")
    await human_sleep(short=False)
    
    await human_scroll(page)
    await human_sleep(short=True)
    
    # 30 % шанс открыть карточку контакта
    if random.random() < 0.3:
        await open_contact(page)


async def open_contact(page):
    """Открытие случайного контакта из списка."""
    logger.info("Открытие случайного контакта.")
    
    try:
        await page.wait_for_selector(CONTACT_ROW, timeout=15000)
        contacts = await page.locator(CONTACT_ROW).all()
        
        if contacts:
            target_contact = random.choice(contacts)
            link = target_contact.locator("a").first
            if await link.is_visible():
                await human_click(page, link)
                await human_sleep(short=False)
                
                # Просмотр истории активности контакта
                await human_scroll(page, scroll_amount=600)
                await human_sleep(short=True)
        else:
            logger.warning("Список контактов загружен, но строки не найдены.")
    except Exception as e:
        logger.error(f"Не удалось открыть контакт: {e}")
