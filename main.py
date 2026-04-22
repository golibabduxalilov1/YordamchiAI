import asyncio
import logging
import os
from utils.logging_config import configure_asyncio_exception_logging, setup_logging

setup_logging()

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import settings
from bot.handlers import router
from bot.middlewares import AuthMiddleware
from services.telegram_ctrl import TelegramController

logger = logging.getLogger(__name__)


async def main():
    configure_asyncio_exception_logging(asyncio.get_running_loop())
    os.makedirs("session", exist_ok=True)

    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.message.middleware(AuthMiddleware())
    dp.include_router(router)

    telegram_ctrl = TelegramController()
    await telegram_ctrl.start()
    dp["telegram_ctrl"] = telegram_ctrl

    try:
        logger.info("Bot polling started")
        await dp.start_polling(bot)
    except Exception:
        logger.exception("Bot stopped because of an error")
        raise
    finally:
        await telegram_ctrl.stop()
        await bot.session.close()
        logger.info("Bot stopped")


try:
    if __name__ == "__main__":
        asyncio.run(main())
except:
    print("Jarayon tugadi")
