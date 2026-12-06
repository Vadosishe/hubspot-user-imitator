import asyncio
import logging
import sys
import config
from scheduler import run_scheduled

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("runner")

async def main():
    if not config.PROFILE_DIR.exists():
        logger.error("Нет папки профилей.")
        sys.exit(1)
        
    profiles = [d for d in os.listdir(config.PROFILE_DIR) if (config.PROFILE_DIR / d).is_dir()]
    if not profiles:
        logger.error("Профили не найдены.")
        sys.exit(1)
        
    logger.info(f"Запуск для: {', '.join(profiles)}")
    await run_scheduled(profiles, loop=False)

if __name__ == "__main__":
    import os
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
