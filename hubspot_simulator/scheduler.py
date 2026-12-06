"""
Планировщик рабочих часов.
Запускает сессии пользователей только в рабочее время,
с рандомной задержкой между стартами и паузами между циклами.
"""
import asyncio
import os
import random
import logging
from datetime import datetime, time as dtime
import config
from user_session import UserSession

logger = logging.getLogger("scheduler")


def _is_work_time() -> bool:
    """Проверяет, находимся ли мы сейчас в рабочих часах."""
    now = datetime.now().time()
    start = dtime(config.WORK_HOUR_START, 0)
    end = dtime(config.WORK_HOUR_END, 0)
    return start <= now < end


def _seconds_until_work_start() -> float:
    """Считает, сколько секунд до начала рабочего дня."""
    now = datetime.now()
    start_today = now.replace(
        hour=config.WORK_HOUR_START, minute=0, second=0, microsecond=0
    )
    if now >= start_today:
        # Уже прошло — ждём завтрашнего дня
        from datetime import timedelta
        start_today += timedelta(days=1)
    return (start_today - now).total_seconds()


async def run_scheduled(
    profiles: list[str],
    headless: bool | None = None,
    record_video: bool | None = None,
    slow_mo: int | None = None,
    screenshot_on_error: bool | None = None,
    loop: bool = True,
    stop_event: asyncio.Event | None = None,
):
    """
    Запускает сессии пользователей по расписанию.

    Параметры:
        profiles:    список имён профилей
        loop:        если True — после завершения ждёт и запускает снова
        stop_event:  asyncio.Event для остановки из GUI
    """
    stop_event = stop_event or asyncio.Event()

    while not stop_event.is_set():
        # ── Ожидание рабочего времени ────────────────────
        if not _is_work_time():
            wait = _seconds_until_work_start()
            logger.info(
                f"⏰ Вне рабочих часов ({config.WORK_HOUR_START}:00–"
                f"{config.WORK_HOUR_END}:00). Сон {wait / 60:.0f} мин."
            )
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=wait)
            except asyncio.TimeoutError:
                pass
            if stop_event.is_set():
                break
            continue

        # ── Запуск сессий с рандомной задержкой ───────────
        logger.info(f"▶ Запуск цикла для {len(profiles)} профилей.")
        sem = asyncio.Semaphore(config.MAX_CONCURRENT_USERS)
        tasks = []

        for i, profile in enumerate(profiles):
            if stop_event.is_set():
                break

            # Задержка между стартами (кроме первого)
            if i > 0:
                delay = random.uniform(
                    config.STARTUP_DELAY_MIN,
                    config.STARTUP_DELAY_MAX,
                )
                logger.info(
                    f"  ⏳ Задержка {delay:.0f} сек перед стартом «{profile}»."
                )
                try:
                    await asyncio.wait_for(stop_event.wait(), timeout=delay)
                except asyncio.TimeoutError:
                    pass
                if stop_event.is_set():
                    break

            async def _worker(sem, pname):
                async with sem:
                    session = UserSession(
                        pname,
                        headless=headless,
                        record_video=record_video,
                        slow_mo=slow_mo,
                        screenshot_on_error=screenshot_on_error,
                    )
                    await session.run()

            tasks.append(asyncio.create_task(_worker(sem, profile)))

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
            logger.info("✔ Все сессии цикла завершены.")

        if not loop:
            break

        # ── Пауза между циклами ──────────────────────────
        pause = random.uniform(
            config.PAUSE_BETWEEN_SESSIONS_MIN,
            config.PAUSE_BETWEEN_SESSIONS_MAX,
        )
        logger.info(f"💤 Пауза {pause / 60:.0f} мин до следующего цикла.")
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=pause)
        except asyncio.TimeoutError:
            pass

    logger.info("■ Планировщик остановлен.")
