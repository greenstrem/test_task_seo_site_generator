import sys
import re
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent.parent))

from site_generator import SiteGenerator
from logger import cyber_log
import os


def generate_site_task():
    try:
        cyber_log.info("Начинаю генерацию сайта")

        templates_dir = Path("/app/templates")
        output_dir = Path("/app/public")
        configs_dir = Path("/app/configs")

        cyber_log.debug(f"templates_dir: {templates_dir}")
        cyber_log.debug(f"output_dir: {output_dir}")
        cyber_log.debug(f"configs_dir: {configs_dir}")

        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        openrouter_model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o")
        pandascore_token = os.getenv("PANDASCORE_TOKEN")
        use_api = os.getenv("USE_API", "false").lower() == "true"
        use_ai_design = os.getenv("USE_AI_DESIGN", "false").lower() == "true"

        generator = SiteGenerator(
            logger=cyber_log,
            openrouter_api_key=openrouter_api_key,
            pandascore_token=pandascore_token,
            model_name=openrouter_model,
            templates_dir=str(templates_dir),
            output_dir=str(output_dir),
            configs_dir=str(configs_dir)
        )

        generator.generate(use_api=use_api, use_ai_design=use_ai_design)

        cyber_log.success("Генерация сайта завершена успешно")
        return {"status": "success", "message": "Site generated successfully"}

    except Exception as e:
        cyber_log.error(f"Ошибка при генерации сайта: {e}")
        return {"status": "error", "message": str(e)}


def regenerate_css_task(page: str = None):
    """Перегенерировать CSS для всех страниц или для конкретной страницы"""
    try:
        cyber_log.info(f"Начинаю перегенерацию CSS для: {'всех страниц' if not page else f'страницы {page}'}")

        templates_dir = Path("/app/templates")
        output_dir = Path("/app/public")
        configs_dir = Path("/app/configs")

        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        openrouter_model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o")

        generator = SiteGenerator(
            logger=cyber_log,
            openrouter_api_key=openrouter_api_key,
            model_name=openrouter_model,
            templates_dir=str(templates_dir),
            output_dir=str(output_dir),
            configs_dir=str(configs_dir)
        )

        template_path = templates_dir / "index.html"
        if not template_path.exists():
            raise FileNotFoundError(f"Шаблон не найден: {template_path}")

        new_css = generator.ai_designer.generate_css(str(template_path))

        if not new_css:
            cyber_log.warning("CSS не был сгенерирован")
            return {"status": "error", "message": "CSS generation failed"}

        pages = [page] if page else ["yesterday", "today", "tomorrow"]
        updated_pages = []

        for page_name in pages:
            html_path = output_dir / f"{page_name}.html"
            if not html_path.exists():
                cyber_log.warning(f"Страница не найдена: {html_path}")
                continue

            html_content = html_path.read_text(encoding="utf-8")

            style_match = re.search(r"<style>(.*?)</style>", html_content, re.DOTALL)
            if style_match:
                old_style = style_match.group(0)
                new_style = f"<style>\n{new_css}\n</style>"
                updated_html = html_content.replace(old_style, new_style)

                html_path.write_text(updated_html, encoding="utf-8")
                updated_pages.append(page_name)
                cyber_log.file(f"CSS обновлён для страницы: {page_name}")
            else:
                cyber_log.warning(f"Не найден блок <style> в: {html_path}")

        cyber_log.success(f"Перегенерация CSS завершена. Обновлено страниц: {len(updated_pages)}")
        return {"status": "success", "updated_pages": updated_pages}

    except Exception as e:
        cyber_log.error(f"Ошибка при перегенерации CSS: {e}")
        return {"status": "error", "message": str(e)}