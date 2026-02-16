import json
from pathlib import Path
from typing import Dict, Any


class ConfigLoader:
    def __init__(self, configs_dir: str, logger=None):
        self.configs_dir = Path(configs_dir)
        self.logger = logger

    def load_site_config(self) -> Dict[str, Any]:
        config_path = self.configs_dir / "site_config.json"
        if not config_path.exists():
            if self.logger:
                self.logger.warning(f"Конфиг сайта не найден: {config_path}, используем значения по умолчанию")
            return self._default_site_config()

        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        if self.logger:
            self.logger.file(f"Загружен конфиг сайта: {config_path}")
        return config

    def load_seo_config(self) -> Dict[str, Any]:
        config_path = self.configs_dir / "seo_config.json"
        if not config_path.exists():
            if self.logger:
                self.logger.warning(f"SEO конфиг не найден: {config_path}, используем значения по умолчанию")
            return self._default_seo_config()

        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        if self.logger:
            self.logger.file(f"Загружен SEO конфиг: {config_path}")
        return config

    def _default_site_config(self) -> Dict[str, Any]:
        return {
            "site_name": "CyberScore",
            "site_url": "https://example.com"
        }

    def _default_seo_config(self) -> Dict[str, Any]:
        return {
            "default": {
                "org_description": "Киберспортивный портал с расписанием матчей"
            },
            "pages": {
                "yesterday": {
                    "title": "{site_name} - Вчерашние матчи ({date})",
                    "description": "Результаты матчей за {date}",
                    "keywords": "киберспорт, матчи, результаты, {date}",
                    "og_title": "Вчерашние матчи - {site_name}",
                    "og_description": "Все результаты матчей за {date}"
                },
                "today": {
                    "title": "{site_name} - Матчи сегодня ({date})",
                    "description": "Расписание матчей на {date}",
                    "keywords": "киберспорт, матчи, расписание, {date}",
                    "og_title": "Матчи сегодня - {site_name}",
                    "og_description": "Live матчи и расписание на {date}"
                },
                "tomorrow": {
                    "title": "{site_name} - Матчи завтра ({date})",
                    "description": "Предстоящие матчи на {date}",
                    "keywords": "киберспорт, матчи, предстоящие, {date}",
                    "og_title": "Матчи завтра - {site_name}",
                    "og_description": "Ближайшие матчи на {date}"
                }
            }
        }
