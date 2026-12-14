import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from db.database import init_db
from handlers import common, garage, parts, manual_search

logging.basicConfig(level=logging.INFO)


async def main():
    await init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(common.router)
    dp.include_router(manual_search.router)
    dp.include_router(parts.router)
    dp.include_router(garage.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())