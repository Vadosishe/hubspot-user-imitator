"""
Скрипт для ручной авторизации в HubSpot и сохранения сессии.
Добавлена поддержка сохранения учётных данных для авто-логина.
"""
import asyncio
import sys
import argparse
from playwright.async_api import async_playwright
import config
from utils.browser_utils import create_persistent_context
from utils.credentials import save_credentials

async def record_login(profile_name: str, save_creds: bool = False):
    email = ""
    password = ""
    
    if save_creds:
        print(f"\n--- Сохранение учётных данных для «{profile_name}» ---")
        email = input("Введите Email HubSpot: ").strip()
        password = input("Введите Пароль HubSpot: ").strip()
        if not email or not password:
            print("Ошибка: Email и пароль обязательны для сохранения.")
            return

    async with async_playwright() as p:
        # Запускаем в видимом режиме для ручного ввода
        context, page = await create_persistent_context(
            p, profile_name, headless=False
        )
        
        print(f"\n[Профиль: {profile_name}]")
        print("1. Дождитесь загрузки страницы.")
        print("2. Введите логин/пароль/2FA вручную.")
        print("3. После успешного входа в HubSpot закройте браузер.")
        
        await page.goto(config.HUBSPOT_BASE_URL)
        
        # Ждём закрытия браузера пользователем
        try:
            # Ожидание 1 час или пока не закроют
            await page.wait_for_timeout(3600000)
        except:
            pass
        
        await context.close()
        print(f"\n✔ Сессия для «{profile_name}» сохранена в {config.PROFILE_DIR / profile_name}")
        
        if save_creds:
            save_credentials(profile_name, email, password)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ручная авторизация в HubSpot.")
    parser.add_argument("profile", help="Имя профиля (напр. user_001)")
    parser.add_argument("--save", action="store_true", help="Сохранить учётные данные для авто-входа")
    
    args = parser.parse_args()
    
    asyncio.run(record_login(args.profile, args.save))
