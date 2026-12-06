import asyncio
import logging
import random
from utils.credentials import load_credentials
from utils.human_behavior import human_sleep, human_click

logger = logging.getLogger(__name__)

def is_login_page(page):
    url = page.url.lower()
    return "/login" in url or "login.hubspot.com" in url

async def auto_login(page, profile_name):
    creds = load_credentials(profile_name)
    if not creds: return False
    
    email = creds.get("email")
    pwd = creds.get("password")
    if not email or not pwd: return False
    
    logger.info(f"Попытка авто-входа для {profile_name}...")
    try:
        await page.wait_for_load_state("domcontentloaded")
        await human_sleep(short=True)
        
        user_input = page.locator("input#username, input[name='email']").first
        if await user_input.is_visible(timeout=10000):
            await human_click(page, user_input)
            await page.keyboard.type(email, delay=random.randint(50, 100))
            await page.keyboard.press("Enter")
            await human_sleep(short=True)
        
        pwd_input = page.locator("input#password, input[name='password']").first
        if await pwd_input.is_visible(timeout=10000):
            await human_click(page, pwd_input)
            await page.keyboard.type(pwd, delay=random.randint(50, 100))
            await page.keyboard.press("Enter")
            
        for _ in range(30):
            await asyncio.sleep(1)
            if not is_login_page(page):
                logger.info("Авто-вход успешен")
                return True
        return False
    except Exception as e:
        logger.error(f"Ошибка авто-входа: {e}")
        return False
