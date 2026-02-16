"""Точка входа в Telegram-бота"""
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from loguru import logger

from bot.config import config
from bot.handlers import router, api_client


# Настройка логирования
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)


async def main():
    """Главная функция запуска бота"""
    # Проверка конфигурации
    config.validate()
    
    logger.info("🚀 Запуск CyberScore Telegram Bot...")
    logger.info(f"📡 API URL: {config.API_BASE_URL}")
    
    # Инициализация бота
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Подключение роутеров
    dp.include_router(router)
    
    # Обработка shutdown
    async def on_shutdown():
        logger.info("🛑 Остановка бота...")
        await api_client.close()
        await bot.session.close()
        logger.info("✅ Бот остановлен")
    
    dp.shutdown.register(on_shutdown)
    
    # Запуск поллинга
    try:
        logger.info("✅ Бот успешно запущен!")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except KeyboardInterrupt:
        logger.info("⚠️ Получен сигнал прерывания")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
    finally:
        await on_shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Программа завершена")
