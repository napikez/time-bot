import asyncio
import sys

if sys.version_info >= (3, 10):
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())

import os
import time
from datetime import datetime, timezone, timedelta
from pyrogram import Client
from pyrogram.errors import FloodWait
from aiohttp import web

# ===== НАСТРОЙКИ =====
API_ID = 37635168
API_HASH = "47e36b7f99b31f55be222b4200ea94ca"
SESSION_NAME = "time_bot"
MY_USERNAME = "0xzen"
TIMEZONE_OFFSET = 5
TIME_FORMAT = "{%H:%M}"
PREFIX = ""
UPDATE_INTERVAL = 10
# =================================

async def health_check(request):
    return web.Response(text="OK")

async def start_web():
    app = web.Application()
    app.router.add_get('/', health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 10000)
    await site.start()
    print("✅ Веб-сервер запущен на порту 10000")
    while True:
        await asyncio.sleep(3600)

def get_current_time():
    now = datetime.now(timezone.utc)
    local_time = now + timedelta(hours=TIMEZONE_OFFSET)
    return local_time

async def update_name(app):
    try:
        current_time = get_current_time().strftime(TIME_FORMAT)
        new_first_name = f"{PREFIX}{current_time}"
        await app.update_profile(first_name=new_first_name, last_name=MY_USERNAME)
        print(f"✅ Имя: {new_first_name} | Фамилия: {MY_USERNAME}")
    except FloodWait as e:
        print(f"⏳ Флуд-вейт {e.value} сек")
        await asyncio.sleep(e.value)
    except Exception as e:
        print(f"❌ Ошибка: {e}")

async def main():
    app = Client(SESSION_NAME, api_id=API_ID, api_hash=API_HASH)
    try:
        await app.start()
        print(f"🚀 Бот запущен!")
        print(f"📝 Часовой пояс: МСК + 2")
        print(f"📝 Имя: {get_current_time().strftime(TIME_FORMAT)}")
        print(f"📝 Фамилия: {MY_USERNAME} (не меняется)")
        print(f"⏱️ Обновление каждые {UPDATE_INTERVAL} сек.")
        
        asyncio.create_task(start_web())
        
        while True:
            await update_name(app)
            await asyncio.sleep(UPDATE_INTERVAL)
    except KeyboardInterrupt:
        print("\n🛑 Остановлено")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await app.stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Выход...")
