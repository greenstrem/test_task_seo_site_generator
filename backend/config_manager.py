import json
import os
from typing import Any, Dict, Optional

CONFIG_PATH = "configs"


class JSONConfig:
    def __init__(self, filename: str):
        self.filepath = os.path.join(CONFIG_PATH, filename)
        self._ensure_file()

    def _ensure_file(self):
        # Если папки нет – создаём
        os.makedirs(CONFIG_PATH, exist_ok=True)
        # Если файла нет – создаём с пустым объектом
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump({}, f, indent=4, ensure_ascii=False)

    def read(self) -> Dict[str, Any]:
        with open(self.filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def write(self, data: Dict[str, Any]) -> None:
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)


class SEOConfig(JSONConfig):
    def __init__(self):
        super().__init__("seo_config.json")

    def get_page(self, page_name: str) -> Optional[Dict[str, str]]:
        data = self.read()
        return data.get("pages", {}).get(page_name)

    def update_page(self, page_name: str, page_data: Dict[str, str]) -> None:
        data = self.read()
        if "pages" not in data:
            data["pages"] = {}
        # Частичное обновление: объединяем существующие данные с новыми
        current = data["pages"].get(page_name, {})
        current.update(page_data)
        data["pages"][page_name] = current
        self.write(data)

    def delete_page(self, page_name: str) -> None:
        data = self.read()
        if page_name in data.get("pages", {}):
            del data["pages"][page_name]
            self.write(data)


class SiteConfig(JSONConfig):
    def __init__(self):
        super().__init__("site_config.json")

    def get_field(self, field: str) -> Optional[Any]:
        data = self.read()
        return data.get(field)

    def set_field(self, field: str, value: Any) -> None:
        data = self.read()
        data[field] = value
        self.write(data)
