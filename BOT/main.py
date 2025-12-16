

import asyncio

from aiogram import Bot, Dispatcher, types, filters

from config import BOT_TOKEN
from database import db
from handlers import special, crud, checks




async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.include_routers(
        special.router,
        crud.router,
        checks.router,
    )

    await db.create_tables()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())





