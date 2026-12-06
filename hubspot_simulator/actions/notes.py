import random
import logging
from utils.human_behavior import human_sleep, human_click
from utils.selectors import NOTE_TAB_BUTTON, NOTE_TEXTAREA, SAVE_NOTE_BUTTON

logger = logging.getLogger(__name__)

# Примерный список случайных заметок для имитации
SAMPLE_NOTES = [
    "Обсудили детали проекта на созвоне. Клиент ждёт коммерческое предложение к пятнице.",
    "Отправил письмо с уточнениями по договору. Нужно проконтролировать ответ.",
    "Клиент запросил скидку 10 %. Согласовываю с руководителем.",
    "Успешные переговоры, готовим документы к подписанию.",
    "Звонок не состоялся, перенесли на следующую неделю.",
    "Нужно обновить презентацию под специфику этой компании.",
    "Запросил у технического отдела информацию по интеграции.",
    "Подготовил сравнительный анализ для клиента, отправляю завтра.",
    "Встреча перенесена. Согласовать новую дату с менеджером.",
    "Клиент подтвердил интерес, ждём подписания NDA.",
]


async def add_note(page):
    """
    Открывает панель активности (Timeline) и добавляет случайную заметку.
    Функция предполагает, что мы уже находимся внутри карточки (сделки или контакта).
    """
    logger.info("Попытка добавления заметки.")
    try:
        note_tab = page.locator(NOTE_TAB_BUTTON).first
        if await note_tab.is_visible():
            await human_click(page, note_tab)
            await human_sleep(short=True)
            
            textarea = page.locator(NOTE_TEXTAREA).first
            await human_click(page, textarea)
            await human_sleep(short=True)
            
            note_text = random.choice(SAMPLE_NOTES)
            await page.keyboard.type(note_text, delay=random.randint(50, 150))
            await human_sleep(short=True)
            
            save_btn = page.locator(SAVE_NOTE_BUTTON).first
            if await save_btn.is_visible():
                await human_click(page, save_btn)
                logger.info("Заметка успешно добавлена.")
            else:
                logger.warning("Кнопка сохранения заметки не найдена.")
        else:
            logger.warning("Вкладка добавления заметки не найдена на текущей странице.")
            
    except Exception as e:
        logger.error(f"Ошибка при добавлении заметки: {e}")
