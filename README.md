# Генератор сайтов по клику (Тестовое задание)

[![Docker](https://img.shields.io/badge/docker-ready-blue?logo=docker)](https://www.docker.com/)
[![Telegram Bot](https://img.shields.io/badge/telegram-bot-26A5E4?logo=telegram)](https://core.telegram.org/bots)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-API-7B68EE?logo=openai)](https://openrouter.ai/)
[![Pandascore](https://img.shields.io/badge/Pandascore-API-FF6B6B)](https://www.pandascore.co/)

Telegram-бот, который генерирует сайты по клику, используя внешние API: **Pandascore** (для получения данных о киберспорте) и **OpenRouter** (для генерации контента через LLM).

## 🚀 Быстрый старт

### Предварительные требования

- Установленные [Docker](https://docs.docker.com/get-docker/) и [Docker Compose](https://docs.docker.com/compose/install/)
- Аккаунты и токены доступа к сервисам (см. ниже)

### 🔑 Получение токенов

| Сервис       | Где получить                                                                                          | Назначение                           |
|--------------|-------------------------------------------------------------------------------------------------------|--------------------------------------|
| Telegram Bot | [@BotFather](https://t.me/BotFather) в Telegram                                                       | Токен для управления ботом           |
| Pandascore   | [Pandascore Dashboard](https://app.pandascore.co/dashboard/main) после регистрации и подтверждения email | Доступ к данным о киберспорте       |
| OpenRouter   | [OpenRouter Keys](https://openrouter.ai/settings/keys)                                                | Генерация текста через AI-модели     |

## 📦 Установка и запуск

1. **Клонируйте репозиторий**  
   ```bash
   git clone https://github.com/greenstrem/test_task_seo_site_generator.git
   cd test_task_seo_site_generator
   ```

2. **Настройте переменные окружения**  
   В корне проекта находится файл-шаблон `.env.dist`. Скопируйте его в `.env`:
   ```bash
   cp .env.dist .env
   ```
   Откройте `.env` в любом редакторе и укажите ваши ключи:
   ```env
   TELEGRAM_BOT_TOKEN=ваш_токен_бота
   PANDASCORE_ACCESS_TOKEN=ваш_токен_pandascore
   OPENROUTER_API_KEY=ваш_ключ_openrouter
   ```
   Сохраните изменения.

3. **Запустите контейнеры**  
   ```bash
   docker-compose up -d
   ```
   Флаг `-d` запускает контейнеры в фоновом режиме.

После успешного запуска бот будет активен и начнёт отвечать на команды в Telegram.





👨‍💻 Автор: [greenstrem](https://github.com/greenstrem)  
📬 По вопросам и предложениям создавайте [issue](https://github.com/greenstrem/test_task_seo_site_generator/issues)