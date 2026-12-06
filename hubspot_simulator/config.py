import os
from pathlib import Path

# Базовые пути
BASE_DIR = Path(__file__).resolve().parent
PROFILE_DIR = BASE_DIR / "profiles"
LOG_DIR = BASE_DIR / "logs"
MACRO_DIR = BASE_DIR / "macros"
VIDEO_DIR = BASE_DIR / "videos"

for d in [PROFILE_DIR, LOG_DIR, MACRO_DIR, VIDEO_DIR]:
    os.makedirs(str(d), exist_ok=True)

HUBSPOT_BASE_URL = "https://app.hubspot.com"
HUBSPOT_PORTAL_ID = os.environ.get("HUBSPOT_PORTAL_ID", "YOUR_PORTAL_ID")

MAX_CONCURRENT_USERS = 10
MIN_SESSION_TIME = 180
MAX_SESSION_TIME = 600

SHORT_DELAY_MIN = 3
SHORT_DELAY_MAX = 15
LONG_DELAY_MIN = 30
LONG_DELAY_MAX = 120
LONG_DELAY_PROBABILITY = 0.15

WORK_HOUR_START = 8
WORK_HOUR_END = 19
STARTUP_DELAY_MIN = 60
STARTUP_DELAY_MAX = 300
PAUSE_BETWEEN_SESSIONS_MIN = 1800
PAUSE_BETWEEN_SESSIONS_MAX = 3600

HEADLESS = True
RECORD_VIDEO = False
SCREENSHOT_ON_ERROR = True
SLOW_MO = 0

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
]

VIEWPORTS = [{"width": 1920, "height": 1080}, {"width": 1536, "height": 864}]
LOCALES = ["en-US", "ru-RU"]
TIMEZONES = ["Europe/Moscow", "America/New_York"]
