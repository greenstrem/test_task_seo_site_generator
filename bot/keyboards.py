"""Инлайн-клавиатуры для бота"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню бота"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⚙️ Настройки сайта", callback_data="site_config"),
    )
    builder.row(
        InlineKeyboardButton(text="🔍 Настройки SEO", callback_data="seo_menu"),
    )
    builder.row(
        InlineKeyboardButton(text="🚀 Сгенерировать сайт", callback_data="generate_site"),
    )
    builder.row(
        InlineKeyboardButton(text="📥 Скачать сайт (ZIP)", callback_data="download_site"),
        InlineKeyboardButton(text="🗑 Очистить public", callback_data="clear_public"),
    )
    return builder.as_markup()


def get_site_config_keyboard(static_mode: bool) -> InlineKeyboardMarkup:
    """Клавиатура для настроек сайта"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✏️ Изменить site_name", callback_data="edit_site_name"),
    )
    builder.row(
        InlineKeyboardButton(text="✏️ Изменить site_url", callback_data="edit_site_url"),
    )
    builder.row(
        InlineKeyboardButton(
            text=f"🔄 Статический режим: {'✅ ВКЛ' if static_mode else '❌ ВЫКЛ'}",
            callback_data="toggle_static_mode"
        ),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_seo_menu_keyboard() -> InlineKeyboardMarkup:
    """Меню настроек SEO"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📄 Страницы", callback_data="seo_pages"),
    )
    builder.row(
        InlineKeyboardButton(text="🌐 Дефолтные настройки", callback_data="seo_default"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_seo_pages_keyboard(pages: dict) -> InlineKeyboardMarkup:
    """Клавиатура со списком страниц"""
    builder = InlineKeyboardBuilder()
    for page_name in pages.keys():
        builder.row(
            InlineKeyboardButton(text=f"📄 {page_name}", callback_data=f"seo_page_{page_name}"),
        )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="seo_menu"),
    )
    return builder.as_markup()


def get_seo_page_keyboard(page_name: str) -> InlineKeyboardMarkup:
    """Клавиатура для SEO страницы"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✏️ Редактировать", callback_data=f"edit_seo_page_{page_name}"),
    )
    builder.row(
        InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete_seo_page_{page_name}"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="seo_pages"),
    )
    return builder.as_markup()


def get_seo_default_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для дефолтных SEO настроек"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✏️ Редактировать default", callback_data="edit_seo_default"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="seo_menu"),
    )
    return builder.as_markup()


def get_download_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с кнопкой скачивания"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📥 Скачать ZIP", callback_data="download_zip_action"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ В меню", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для отмены ввода"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_input"),
    )
    return builder.as_markup()
