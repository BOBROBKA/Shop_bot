import asyncio
import logging

from App.config import settings
from aiogram import Dispatcher, Bot

from App.handlers import  router
from App.Database.models import async_main

async def main():
    await async_main()
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level = logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Exit')