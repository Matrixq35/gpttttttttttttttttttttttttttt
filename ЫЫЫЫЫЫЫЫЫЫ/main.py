import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters.command import Command
from aiogram.types import Message
from aiogram import F
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from db.engine import async_engine, async_session_maker
from handlers.start import router as start_router
from handlers.accounts import router as accounts_router
from services.proxy import ensure_proxies_in_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def on_startup(bot: Bot):
    logger.info("Starting up... create tables if needed")
    # create tables if not exist
    async with async_engine.begin() as conn:
        from db import models  # ensure models imported
        await conn.run_sync(models.Base.metadata.create_all)
    # Load proxies into DB from file (if any)
    await ensure_proxies_in_db(settings.PROXY_FILE)

async def main():
    bot = Bot(token=settings.BOT_TOKEN, parse_mode="HTML")
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # include routers
    dp.include_router(start_router)
    dp.include_router(accounts_router)

    # start up tasks
    await on_startup(bot)

    try:
        logger.info("Bot polling started")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        await async_engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())
