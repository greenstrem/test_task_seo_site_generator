"""Конфигурация бота"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Настройки бота"""
    
    # Telegram
    BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_API_TOKEN")
    
    # API
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    
    # Тайминг для проверки статуса задачи
    TASK_STATUS_CHECK_INTERVAL: float = 2.0  # секунды
    
    @classmethod
    def validate(cls) -> None:
        """Проверка обязательных настроек"""
        if not cls.BOT_TOKEN:
            raise ValueError("TELEGRAM_BOT_API_TOKEN не найден в .env файле")

config = Config()
