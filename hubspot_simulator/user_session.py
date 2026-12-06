import asyncio
import logging
import time
import random
from datetime import datetime
import config
from utils.browser_utils import create_persistent_context
from behavior_engine import execute_random_behavior
from playwright.async_api import async_playwright

class UserSession:
    def __init__(self, profile_name, headless=None, record_video=None, slow_mo=None, screenshot_on_error=None):
        self.profile_name = profile_name
        self.headless = headless if headless is not None else config.HEADLESS
        self.record_video = record_video if record_video is not None else config.RECORD_VIDEO
        self.slow_mo = slow_mo if slow_mo is not None else config.SLOW_MO
        self.screenshot_on_error = screenshot_on_error if screenshot_on_error is not None else config.SCREENSHOT_ON_ERROR
        self.logger = self._setup_logger()
        self._stop_event = asyncio.Event()

    def _setup_logger(self):
        logger = logging.getLogger(f"session.{self.profile_name}")
        logger.setLevel(logging.INFO)
        log_path = config.LOG_DIR / f"{self.profile_name}.log"
        fh = logging.FileHandler(log_path, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s | %(name)s | %(levelname)s | %(message)s"))
        logger.addHandler(fh)
        return logger

    async def _check_login(self, page):
        from utils.auto_login import is_login_page, auto_login
        if is_login_page(page):
            self.logger.warning("Сессия истекла, пробуем авто-вход...")
            return await auto_login(page, self.profile_name)
        return True

    async def _screenshot(self, page, label="error"):
        if not self.screenshot_on_error: return
        path = config.LOG_DIR / f"{self.profile_name}_{label}_{datetime.now().strftime('%H%M%S')}.png"
        try: await page.screenshot(path=str(path))
        except: pass

    async def run(self):
        duration = random.randint(config.MIN_SESSION_TIME, config.MAX_SESSION_TIME)
        self.logger.info(f"Старт сессии {self.profile_name} на {duration}с")
        start_time = time.time()
        
        try:
            async with async_playwright() as p:
                context, page = await create_persistent_context(
                    p, self.profile_name, headless=self.headless, 
                    record_video=self.record_video, slow_mo=self.slow_mo
                )
                
                while time.time() - start_time < duration and not self._stop_event.is_set():
                    if not await self._check_login(page):
                        await self._screenshot(page, "login_failed")
                        break
                    
                    try:
                        await execute_random_behavior(page)
                    except Exception as e:
                        self.logger.error(f"Ошибка действия: {e}")
                        await self._screenshot(page, "error")
                    
                    await asyncio.sleep(random.uniform(5, 15))
                
                await context.close()
                self.logger.info(f"Сессия {self.profile_name} завершена.")
        except Exception as e:
            self.logger.error(f"Критический сбой: {e}")

    def request_stop(self):
        self._stop_event.set()
