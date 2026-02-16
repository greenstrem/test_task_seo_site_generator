import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader

from .api_client import PandaScoreClient
from .mock_data import MockDataGenerator
from .ai_designer import AIDesigner
from .seo_generator import SEOGenerator
from .config_loader import ConfigLoader


class SiteGenerator:
    def __init__(
        self,
        logger,
        openrouter_api_key: Optional[str] = None,
        pandascore_token: Optional[str] = None,
        model_name: str = "openai/gpt-4o",
        templates_dir: str = "templates",
        output_dir: str = "public",
        configs_dir: str = "configs"
    ):
        self.logger = logger
        self.openrouter_api_key = openrouter_api_key
        self.pandascore_token = pandascore_token
        self.model_name = model_name
        self.templates_dir = Path(templates_dir)
        self.output_dir = Path(output_dir)
        self.configs_dir = Path(configs_dir)
        
        # Инициализация Jinja2
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=False
        )
        
        self.api_client = PandaScoreClient(pandascore_token, logger) if pandascore_token else None
        self.mock_generator = MockDataGenerator(logger)
        self.ai_designer = AIDesigner(openrouter_api_key, model_name, logger)
        self.config_loader = ConfigLoader(configs_dir, logger)

    def generate(self, use_api: bool = False, use_ai_design: bool = False) -> None:
        self.logger.info("Запуск генерации сайта")

        self.output_dir.mkdir(parents=True, exist_ok=True)

        site_config = self.config_loader.load_site_config()
        seo_config = self.config_loader.load_seo_config()

        seo_generator = SEOGenerator(seo_config, site_config, self.logger)

        # Генерируем CSS ОДИН раз для всех страниц
        css_content = None
        if use_ai_design:
            template_path = self.templates_dir / "index.html"
            if not template_path.exists():
                self.logger.error(f"Шаблон не найден: {template_path}")
            else:
                self.logger.info("🎨 Генерация общего дизайна для всех страниц...")
                css_content = self.ai_designer.generate_css(str(template_path))
                if css_content:
                    self.logger.info(f"✅ AI дизайн возвращён: {len(css_content)} символов")
                else:
                    self.logger.warning("⚠️ Не удалось сгенерировать дизайн, будет использован fallback CSS")

        today = datetime.now()
        dates = {
            "yesterday": today - timedelta(days=1),
            "today": today,
            "tomorrow": today + timedelta(days=1)
        }

        for page_name, date_obj in dates.items():
            self.logger.info(f"Генерация страницы: {page_name}")
            self._generate_page(page_name, date_obj, seo_generator, use_api, site_config, css_content)

        self.logger.success("Генерация сайта завершена")

    def _generate_page(
        self,
        page_name: str,
        date: datetime,
        seo_generator: SEOGenerator,
        use_api: bool,
        site_config: Dict[str, Any],
        css_content: Optional[str] = None
    ) -> None:
        date_str = date.strftime("%Y-%m-%d")

        if use_api and self.api_client:
            matches_data = self.api_client.fetch_matches(date_str)
            if matches_data:
                matches = [self.api_client.transform_match(m) for m in matches_data]
            else:
                self.logger.warning(f"Не удалось получить данные из API для {date_str}, используем мок-данные")
                matches = self.mock_generator.generate_matches(date)
        else:
            matches = self.mock_generator.generate_matches(date)

        self.logger.match(f"Сгенерировано {len(matches)} матчей для {page_name}")

        seo = seo_generator.generate(page_name, date, static_mode=True)

        html_content = self._render_html(
            matches, 
            seo, 
            site_config, 
            css_content,
            page_name,
            date
        )

        output_path = self.output_dir / f"{page_name}.html"
        output_path.write_text(html_content, encoding="utf-8")
        self.logger.file(f"Страница сохранена: {output_path}")

    def _render_html(
        self,
        matches: list,
        seo: Dict[str, str],
        site_config: Dict[str, Any],
        css_content: Optional[str] = None,
        page: str = "today",
        date: datetime = None
    ) -> str:
        # Загружаем шаблон через Jinja2
        template = self.jinja_env.get_template("index.html")
        
        # Подготавливаем контекст для шаблона
        context = {
            "matches": matches,
            "seo": seo,
            "site_name": site_config.get("site_name", "CyberScore"),
            "site_url": site_config.get("site_url", "https://cyberscore.example.com"),
            "page": page,
            "date": date,
            "static_mode": True,
            "now_year": datetime.now().year,
            "css_content": css_content
        }
        
        # Рендерим шаблон
        html = template.render(**context)
        
        if css_content:
            import re
            style_pattern = r"<style>(.*?)</style>"
            match = re.search(style_pattern, html, re.DOTALL)
            if match:
                html = html.replace(match.group(0), f"<style>\n{css_content}\n</style>")
                self.logger.design("CSS обновлен через AI")

        return html
