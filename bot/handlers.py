import asyncio

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile

from bot.config import config
from bot.keyboards import (
    get_main_menu_keyboard,
    get_site_config_keyboard,
    get_seo_menu_keyboard,
    get_seo_pages_keyboard,
    get_seo_page_keyboard,
    get_seo_default_keyboard,
    get_download_keyboard,
    get_cancel_keyboard,
)
from bot.states import EditSiteConfig, EditSeoDefault, EditSeoPage
from bot.services.api_client import CyberScoreAPI, APIError

router = Router()
api_client = CyberScoreAPI(config.API_BASE_URL)


# ==================== ГЛАВНОЕ МЕНЮ ====================

@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    text = (
        "🤖 <b>Привет! Я CyberScore Bot</b>\n\n"
        "🚀 Твой пульт управления генератором статических сайтов.\n\n"
        "Выберите действие из меню ниже:"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=get_main_menu_keyboard())


@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery):
    """Возврат в главное меню"""
    text = (
        "🤖 <b>Главное меню</b>\n\n"
        "Выберите действие:"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_main_menu_keyboard())
    await callback.answer()


# ==================== НАСТРОЙКИ САЙТА ====================

@router.callback_query(F.data == "site_config")
async def cb_site_config(callback: CallbackQuery):
    """Показать настройки сайта"""
    try:
        site_config = await api_client.get_site_config()
        
        text = (
            "⚙️ <b>Настройки сайта</b>\n\n"
            f"<b>📌 Название:</b> <code>{site_config['site_name']}</code>\n"
            f"<b>🔗 URL:</b> <code>{site_config['site_url']}</code>\n"
            f"<b>🔄 Статический режим:</b> {'✅ ВКЛ' if site_config['static_mode'] else '❌ ВЫКЛ'}"
        )
        
        keyboard = get_site_config_keyboard(site_config['static_mode'])
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
        await callback.answer()
    except APIError as e:
        await callback.message.edit_text(f"❌ Ошибка получения настроек: {e}")
        await callback.answer()


@router.callback_query(F.data == "toggle_static_mode")
async def cb_toggle_static_mode(callback: CallbackQuery):
    """Переключить статический режим"""
    try:
        site_config = await api_client.get_site_config()
        new_mode = not site_config['static_mode']
        
        await api_client.update_site_field("static_mode", new_mode)
        
        status = "✅ ВКЛ" if new_mode else "❌ ВЫКЛ"
        await callback.answer(f"🔄 Статический режим: {status}")
        
        # Обновить отображение
        await cb_site_config(callback)
    except APIError as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)


# ==================== РЕДАКТИРОВАНИЕ НАСТРОЕК САЙТА ====================

@router.callback_query(F.data == "edit_site_name")
async def cb_edit_site_name(callback: CallbackQuery, state: FSMContext):
    """Начать редактирование site_name"""
    await state.set_state(EditSiteConfig.waiting_for_site_name)
    
    text = (
        "✏️ <b>Изменение названия сайта</b>\n\n"
        "Введите новое название:"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.callback_query(F.data == "edit_site_url")
async def cb_edit_site_url(callback: CallbackQuery, state: FSMContext):
    """Начать редактирование site_url"""
    await state.set_state(EditSiteConfig.waiting_for_site_url)
    
    text = (
        "✏️ <b>Изменение URL сайта</b>\n\n"
        "Введите новый URL (с https://):"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(EditSiteConfig.waiting_for_site_name)
async def process_site_name(message: Message, state: FSMContext):
    """Обработать ввод site_name"""
    new_name = message.text.strip()
    if not new_name:
        await message.answer("❌ Название не может быть пустым. Попробуйте снова:")
        return
    
    try:
        await api_client.update_site_field("site_name", new_name)
        await state.clear()
        
        text = f"✅ Название изменено на: <code>{new_name}</code>"
        await message.answer(text, parse_mode="HTML", reply_markup=get_site_config_keyboard(False))
    except APIError as e:
        await message.answer(f"❌ Ошибка: {e}\n\nПопробуйте снова:")


@router.message(EditSiteConfig.waiting_for_site_url)
async def process_site_url(message: Message, state: FSMContext):
    """Обработать ввод site_url"""
    new_url = message.text.strip()
    if not new_url:
        await message.answer("❌ URL не может быть пустым. Попробуйте снова:")
        return
    
    try:
        await api_client.update_site_field("site_url", new_url)
        await state.clear()
        
        text = f"✅ URL изменен на: <code>{new_url}</code>"
        await message.answer(text, parse_mode="HTML", reply_markup=get_site_config_keyboard(False))
    except APIError as e:
        await message.answer(f"❌ Ошибка: {e}\n\nПопробуйте снова:")


# ==================== НАСТРОЙКИ SEO ====================

@router.callback_query(F.data == "seo_menu")
async def cb_seo_menu(callback: CallbackQuery):
    """Показать меню SEO"""
    text = (
        "🔍 <b>Настройки SEO</b>\n\n"
        "Выберите раздел:"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_seo_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "seo_pages")
async def cb_seo_pages(callback: CallbackQuery):
    """Показать список страниц"""
    try:
        seo_config = await api_client.get_seo_config()
        pages = seo_config.get("pages", {})
        
        if not pages:
            text = "📄 <b>Страницы</b>\n\n❌ Страницы не настроены"
            keyboard = get_seo_menu_keyboard()
        else:
            text = "📄 <b>Страницы</b>\n\nВыберите страницу:"
            keyboard = get_seo_pages_keyboard(pages)
        
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
        await callback.answer()
    except APIError as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")
        await callback.answer()


@router.callback_query(F.data.startswith("seo_page_"))
async def cb_seo_page(callback: CallbackQuery):
    """Показать SEO конкретной страницы"""
    page_name = callback.data.split("_", 2)[2]
    
    try:
        page_data = await api_client.get_seo_page(page_name)
        
        text = (
            f"📄 <b>SEO страницы: {page_name}</b>\n\n"
            f"<b>📌 Title:</b> <code>{page_data.get('title', '-')}</code>\n"
            f"<b>📝 Description:</b> <code>{page_data.get('description', '-')}</code>\n"
            f"<b>🔑 Keywords:</b> <code>{page_data.get('keywords', '-')}</code>"
        )
        
        keyboard = get_seo_page_keyboard(page_name)
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
        await callback.answer()
    except APIError as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")
        await callback.answer()


@router.callback_query(F.data == "seo_default")
async def cb_seo_default(callback: CallbackQuery):
    """Показать дефолтные SEO настройки"""
    try:
        seo_config = await api_client.get_seo_config()
        default = seo_config.get("default", {})
        
        text = (
            "🌐 <b>Дефолтные SEO настройки</b>\n\n"
            f"<b>📌 Title:</b> <code>{default.get('title', '-')}</code>\n"
            f"<b>📝 Description:</b> <code>{default.get('description', '-')}</code>\n"
            f"<b>🔑 Keywords:</b> <code>{default.get('keywords', '-')}</code>"
        )
        
        keyboard = get_seo_default_keyboard()
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
        await callback.answer()
    except APIError as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")
        await callback.answer()


# ==================== РЕДАКТИРОВАНИЕ SEO ====================

@router.callback_query(F.data == "edit_seo_default")
async def cb_edit_seo_default(callback: CallbackQuery, state: FSMContext):
    """Начать редактирование дефолтных SEO"""
    await state.set_state(EditSeoDefault.waiting_for_title)
    
    text = (
        "✏️ <b>Редактирование дефолтных SEO</b>\n\n"
        "Шаг 1/3: Введите <b>title</b>:"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("edit_seo_page_"))
async def cb_edit_seo_page(callback: CallbackQuery, state: FSMContext):
    """Начать редактирование SEO страницы"""
    page_name = callback.data.split("_", 3)[3]
    await state.update_data(page_name=page_name)
    await state.set_state(EditSeoPage.waiting_for_title)
    
    text = (
        f"✏️ <b>Редактирование SEO: {page_name}</b>\n\n"
        "Шаг 1/3: Введите <b>title</b>:"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("delete_seo_page_"))
async def cb_delete_seo_page(callback: CallbackQuery):
    """Удалить SEO страницу"""
    page_name = callback.data.split("_", 3)[3]
    
    try:
        await api_client.delete_seo_page(page_name)
        await callback.answer(f"✅ Страница {page_name} удалена")
        await cb_seo_pages(callback)
    except APIError as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)


# Обработчики ввода для EditSeoDefault
@router.message(EditSeoDefault.waiting_for_title)
async def process_seo_default_title(message: Message, state: FSMContext):
    """Обработать ввод title для default"""
    title = message.text.strip()
    await state.update_data(title=title)
    
    text = "✏️ <b>Редактирование дефолтных SEO</b>\n\nШаг 2/3: Введите <b>description</b>:"
    await message.answer(text, parse_mode="HTML")
    await state.set_state(EditSeoDefault.waiting_for_description)


@router.message(EditSeoDefault.waiting_for_description)
async def process_seo_default_description(message: Message, state: FSMContext):
    """Обработать ввод description для default"""
    description = message.text.strip()
    await state.update_data(description=description)
    
    text = "✏️ <b>Редактирование дефолтных SEO</b>\n\nШаг 3/3: Введите <b>keywords</b> (через запятую):"
    await message.answer(text, parse_mode="HTML")
    await state.set_state(EditSeoDefault.waiting_for_keywords)


@router.message(EditSeoDefault.waiting_for_keywords)
async def process_seo_default_keywords(message: Message, state: FSMContext):
    """Обработать ввод keywords для default"""
    keywords = message.text.strip()
    data = await state.get_data()
    
    try:
        seo_config = await api_client.get_seo_config()
        seo_config["default"] = {
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "keywords": keywords
        }
        await api_client.update_seo_config(seo_config)
        
        await state.clear()
        await message.answer("✅ Дефолтные SEO обновлены!", reply_markup=get_seo_menu_keyboard())
    except APIError as e:
        await message.answer(f"❌ Ошибка: {e}\n\nПопробуйте снова:")


# Обработчики ввода для EditSeoPage
@router.message(EditSeoPage.waiting_for_title)
async def process_seo_page_title(message: Message, state: FSMContext):
    """Обработать ввод title для страницы"""
    title = message.text.strip()
    await state.update_data(title=title)
    
    text = "✏️ <b>Редактирование SEO страницы</b>\n\nШаг 2/3: Введите <b>description</b>:"
    await message.answer(text, parse_mode="HTML")
    await state.set_state(EditSeoPage.waiting_for_description)


@router.message(EditSeoPage.waiting_for_description)
async def process_seo_page_description(message: Message, state: FSMContext):
    """Обработать ввод description для страницы"""
    description = message.text.strip()
    await state.update_data(description=description)
    
    text = "✏️ <b>Редактирование SEO страницы</b>\n\nШаг 3/3: Введите <b>keywords</b> (через запятую):"
    await message.answer(text, parse_mode="HTML")
    await state.set_state(EditSeoPage.waiting_for_keywords)


@router.message(EditSeoPage.waiting_for_keywords)
async def process_seo_page_keywords(message: Message, state: FSMContext):
    """Обработать ввод keywords для страницы"""
    keywords = message.text.strip()
    data = await state.get_data()
    page_name = data.get("page_name")
    
    try:
        page_data = {
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "keywords": keywords
        }
        await api_client.update_seo_page(page_name, page_data)
        
        await state.clear()
        await message.answer(f"✅ SEO страницы {page_name} обновлено!", reply_markup=get_seo_menu_keyboard())
    except APIError as e:
        await message.answer(f"❌ Ошибка: {e}\n\nПопробуйте снова:")


# ==================== ГЕНЕРАЦИЯ САЙТА ====================

@router.callback_query(F.data == "generate_site")
async def cb_generate_site(callback: CallbackQuery, bot: Bot):
    """Запустить генерацию сайта"""
    try:
        response = await api_client.generate_site()
        task_id = response.get("task_id")
        
        text = f"⏳ Задача <code>{task_id}</code> добавлена в очередь.\n\nСтатус: <b>queued</b>"
        message = await callback.message.edit_text(text, parse_mode="HTML")
        await callback.answer()
        
        # Запустить фоновую задачу для отслеживания статуса
        asyncio.create_task(track_task_status(bot, message.chat.id, message.message_id, task_id))
    except APIError as e:
        await callback.message.edit_text(f"❌ Ошибка запуска генерации: {e}")
        await callback.answer()


async def track_task_status(bot: Bot, chat_id: int, message_id: int, task_id: str):
    """Отслеживать статус задачи генерации"""
    last_status = "queued"
    
    while True:
        try:
            task_info = await api_client.get_task_status(task_id)
            status = task_info.get("status")
            
            if status != last_status:
                # Статус изменился - обновить сообщение
                last_status = status
                
                if status == "started":
                    text = f"⏳ Задача <code>{task_id}</code>\n\nСтатус: <b>started</b>\n🔄 Генерация в процессе..."
                    await bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=text,
                        parse_mode="HTML"
                    )
                elif status == "finished":
                    result = task_info.get("result", {})
                    pages = result.get("pages", [])
                    
                    pages_list = "\n".join(f"  • {page}" for page in pages)
                    text = (
                        f"✅ Задача <code>{task_id}</code> завершена!\n\n"
                        f"<b>Сгенерированные страницы:</b>\n{pages_list}"
                    )
                    await bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=text,
                        parse_mode="HTML",
                        reply_markup=get_download_keyboard()
                    )
                    break
                elif status == "failed":
                    error = task_info.get("error", "Неизвестная ошибка")
                    text = (
                        f"❌ Задача <code>{task_id}</code> завершилась с ошибкой!\n\n"
                        f"<b>Ошибка:</b> <code>{error}</code>"
                    )
                    await bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=text,
                        parse_mode="HTML"
                    )
                    break
            
            # Если статус не изменился, подождать перед следующей проверкой
            if status in ["queued", "started"]:
                await asyncio.sleep(config.TASK_STATUS_CHECK_INTERVAL)
            else:
                # Статус конечный (finished/failed)
                break
                
        except APIError as e:
            text = f"❌ Ошибка проверки статуса задачи: {e}"
            try:
                await bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=text,
                    parse_mode="HTML"
                )
            except Exception:
                pass
            break


# ==================== СКАЧИВАНИЕ И ОЧИСТКА ====================

@router.callback_query(F.data == "download_site")
async def cb_download_site(callback: CallbackQuery, bot: Bot):
    """Скачать сайт"""
    try:
        zip_data = await api_client.download_public()
        
        # Создаем BufferedInputFile для aiogram 3.x
        document = BufferedInputFile(zip_data, filename="site.zip")
        
        await bot.send_document(
            callback.message.chat.id,
            document=document,
            caption="📥 Вот ваш сгенерированный сайт!"
        )
        await callback.answer("✅ Файл отправлен")
    except APIError as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)


@router.callback_query(F.data == "download_zip_action")
async def cb_download_zip_action(callback: CallbackQuery, bot: Bot):
    """Скачать ZIP из результата генерации"""
    await cb_download_site(callback, bot)


@router.callback_query(F.data == "clear_public")
async def cb_clear_public(callback: CallbackQuery):
    """Очистить папку public"""
    try:
        await api_client.clear_public()
        text = "🗑 <b>Папка public очищена!</b>\n\nВсе сгенерированные файлы удалены."
        await callback.message.edit_text(text, parse_mode="HTML")
        await callback.answer("✅ Очистка выполнена")
    except APIError as e:
        await callback.message.edit_text(f"❌ Ошибка очистки: {e}")
        await callback.answer()


# ==================== ОТМЕНА ВВОДА ====================

@router.callback_query(F.data == "cancel_input")
async def cb_cancel_input(callback: CallbackQuery, state: FSMContext):
    """Отменить ввод"""
    await state.clear()
    await callback.message.edit_text("❌ Ввод отменен", reply_markup=get_main_menu_keyboard())
    await callback.answer()
