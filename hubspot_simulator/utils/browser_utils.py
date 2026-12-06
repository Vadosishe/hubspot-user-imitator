import os
import random
import json
import config

_FINGERPRINT_FILE = "fingerprint.json"


def _get_or_create_fingerprint(profile_path):
    """
    Для каждого профиля фиксирует user-agent, viewport, locale, timezone
    при первом запуске и затем читает из файла.
    """
    fp_path = profile_path / _FINGERPRINT_FILE
    if fp_path.exists():
        with open(fp_path, "r", encoding="utf-8") as f:
            return json.load(f)
    
    fingerprint = {
        "user_agent": random.choice(config.USER_AGENTS),
        "viewport": random.choice(config.VIEWPORTS),
        "locale": random.choice(config.LOCALES),
        "timezone": random.choice(config.TIMEZONES),
    }
    with open(fp_path, "w", encoding="utf-8") as f:
        json.dump(fingerprint, f, indent=2)
    return fingerprint


async def create_persistent_context(
    playwright,
    profile_name: str,
    headless: bool | None = None,
    record_video: bool | None = None,
    slow_mo: int | None = None,
):
    """
    Создаёт постоянный профиль браузера. Параметры headless / record_video /
    slow_mo берутся из аргументов или из config по умолчанию.
    """
    profile_path = config.PROFILE_DIR / profile_name
    os.makedirs(profile_path, exist_ok=True)
    
    fp = _get_or_create_fingerprint(profile_path)
    
    headless = headless if headless is not None else config.HEADLESS
    record_video = record_video if record_video is not None else config.RECORD_VIDEO
    slow_mo = slow_mo if slow_mo is not None else config.SLOW_MO

    launch_kwargs = dict(
        user_data_dir=str(profile_path),
        headless=headless,
        user_agent=fp["user_agent"],
        viewport=fp["viewport"],
        locale=fp["locale"],
        timezone_id=fp["timezone"],
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
        ],
        ignore_default_args=["--enable-automation"],
    )
    
    if slow_mo > 0:
        launch_kwargs["slow_mo"] = slow_mo
    
    if record_video:
        video_dir = config.VIDEO_DIR / profile_name
        os.makedirs(video_dir, exist_ok=True)
        launch_kwargs["record_video_dir"] = str(video_dir)
        launch_kwargs["record_video_size"] = {"width": 1280, "height": 720}

    context = await playwright.chromium.launch_persistent_context(**launch_kwargs)
    
    if context.pages:
        page = context.pages[0]
    else:
        page = await context.new_page()
        
    return context, page
