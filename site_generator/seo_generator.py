"""Генерация SEO-метаданных для страниц."""

from datetime import datetime
from typing import Dict, Any


class SEOGenerator:
    def __init__(self, seo_config: Dict[str, Any], site_config: Dict[str, Any], logger=None):
        self.seo_config = seo_config
        self.site_config = site_config
        self.logger = logger

    def generate(self, page: str, date: datetime, static_mode: bool) -> Dict[str, str]:
        date_str = date.strftime("%d.%m.%Y")
        page_config = self.seo_config.get("pages", {}).get(page, {})

        def format_str(template: str) -> str:
            return template.format(
                site_name=self.site_config.get("site_name", "Site"),
                date=date_str
            )

        canonical = f"{page}.html" if static_mode else f"/{page}"
        og_url = f"{self.site_config.get('site_url', '')}/{page}.html" if static_mode else f"{self.site_config.get('site_url', '')}/{page}"

        return {
            "title": format_str(page_config.get("title", "{site_name}")),
            "description": format_str(page_config.get("description", "")),
            "keywords": page_config.get("keywords", ""),
            "canonical": canonical,
            "og_title": format_str(page_config.get("og_title", "{site_name}")),
            "og_description": format_str(page_config.get("og_description", "")),
            "og_url": og_url,
            "org_description": self.seo_config.get("default", {}).get("org_description", "")
        }
