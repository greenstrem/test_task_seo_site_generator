"""Модуль генератора статического сайта.

Пример использования:
    from site_generator import SiteGenerator
    from logger import cyber_log
    
    generator = SiteGenerator(
        logger=cyber_log,
        openrouter_api_key="...",
        pandascore_token="...",
        model_name="openai/gpt-4o"
    )
    
    generator.generate(use_api=True, use_ai_design=True)
"""

from .generator import SiteGenerator

__version__ = "1.0.0"
__all__ = ["SiteGenerator"]
