"""Состояния FSM для бота"""
from aiogram.fsm.state import State, StatesGroup


class EditSiteConfig(StatesGroup):
    """Редактирование настроек сайта"""
    waiting_for_site_name = State()
    waiting_for_site_url = State()


class EditSeoDefault(StatesGroup):
    """Редактирование дефолтных SEO настроек"""
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_keywords = State()


class EditSeoPage(StatesGroup):
    """Редактирование SEO конкретной страницы"""
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_keywords = State()
