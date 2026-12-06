"""
Запись макросов. Открывает браузер с профилем и записывает
все клики, ввод текста и навигацию в JSON-файл.
"""
import asyncio
import sys
import json
import logging
import time
from datetime import datetime
from playwright.async_api import async_playwright
import config
from utils.browser_utils import create_persistent_context

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger("macro_recorder")


class MacroRecorder:
    """Записывает действия пользователя в браузере."""

    def __init__(self):
        self.actions: list[dict] = []
        self._last_time: float = 0

    def _elapsed(self) -> int:
        """Возвращает ms с последнего действия."""
        now = time.time()
        if self._last_time == 0:
            self._last_time = now
            return 0
        delta = int((now - self._last_time) * 1000)
        self._last_time = now
        return delta

    def _record(self, action: dict):
        """Добавляет паузу перед действием и само действие."""
        wait_ms = self._elapsed()
        if wait_ms > 300:
            self.actions.append({"action": "wait", "ms": wait_ms})
        self.actions.append(action)
        logger.info(f"  📝 {action}")

    # ── Обработчики событий страницы ──────────────────────

    def on_navigation(self, frame):
        """Вызывается при навигации (frame.on('navigated'))."""
        url = frame.url
        if frame == frame.page.main_frame:
            self._record({"action": "goto", "url": url})

    def on_console(self, msg):
        """Для внутренних нужд — не записывается."""
        pass

    # ── Подключение перехватчиков ─────────────────────────

    async def attach(self, page):
        """Подключает перехватчики кликов и ввода через JS + CDP."""
        page.on("framenavigated", self.on_navigation)

        # Используем JS для перехвата кликов и ввода на уровне DOM
        await page.evaluate("""() => {
            window.__macro_events = [];
            
            document.addEventListener('click', (e) => {
                const el = e.target;
                const selector = (() => {
                    if (el.id) return '#' + el.id;
                    if (el.getAttribute('data-selenium-test')) 
                        return '[data-selenium-test="' + el.getAttribute('data-selenium-test') + '"]';
                    if (el.getAttribute('data-test-id'))
                        return '[data-test-id="' + el.getAttribute('data-test-id') + '"]';
                    if (el.className && typeof el.className === 'string')
                        return el.tagName.toLowerCase() + '.' + el.className.split(' ').join('.');
                    return el.tagName.toLowerCase();
                })();
                window.__macro_events.push({
                    action: 'click',
                    selector: selector,
                    x: e.clientX,
                    y: e.clientY,
                    text: el.innerText ? el.innerText.substring(0, 50) : ''
                });
            }, true);
            
            document.addEventListener('input', (e) => {
                const el = e.target;
                if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable) {
                    const selector = (() => {
                        if (el.id) return '#' + el.id;
                        if (el.name) return el.tagName.toLowerCase() + '[name="' + el.name + '"]';
                        return el.tagName.toLowerCase();
                    })();
                    // Debounce: обновляем последний ввод если тот же селектор
                    const last = window.__macro_events[window.__macro_events.length - 1];
                    if (last && last.action === 'type' && last.selector === selector) {
                        last.text = el.value || el.innerText || '';
                    } else {
                        window.__macro_events.push({
                            action: 'type',
                            selector: selector,
                            text: el.value || el.innerText || ''
                        });
                    }
                }
            }, true);
        }""")

    async def collect_js_events(self, page):
        """Собирает накопленные DOM-события из JS."""
        events = await page.evaluate("""() => {
            const evts = window.__macro_events || [];
            window.__macro_events = [];
            return evts;
        }""")
        for evt in events:
            self._record(evt)

    # ── Сохранение ────────────────────────────────────────

    def save(self, path: str):
        """Сохраняет записанные действия в JSON-файл."""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.actions, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Макрос сохранён: {path} ({len(self.actions)} действий)")


async def record_macro(profile_name: str, macro_name: str):
    """Запускает браузер и записывает макрос."""
    recorder = MacroRecorder()

    async with async_playwright() as p:
        context, page = await create_persistent_context(
            p, profile_name, headless=False
        )
        
        logger.info("Браузер открыт. Выполняйте действия в HubSpot.")
        logger.info("Закройте браузер, когда закончите. Макрос сохранится автоматически.")
        
        await recorder.attach(page)
        
        try:
            while True:
                await asyncio.sleep(1)
                await recorder.collect_js_events(page)
        except Exception as e:
            if "Target closed" in str(e) or "Connection closed" in str(e):
                logger.info("Браузер закрыт.")
            else:
                logger.warning(f"Завершено: {e}")
        
        # Сохраняем макрос
        save_path = config.MACRO_DIR / f"{macro_name}.json"
        recorder.save(str(save_path))
        
        try:
            await context.close()
        except:
            pass


async def main():
    if len(sys.argv) < 3:
        print("Использование: python macro_recorder.py <профиль> <имя_макроса>")
        print("Пример: python macro_recorder.py user_001 мой_сценарий")
        sys.exit(1)
    
    profile_name = sys.argv[1]
    macro_name = sys.argv[2]
    await record_macro(profile_name, macro_name)


if __name__ == "__main__":
    asyncio.run(main())
