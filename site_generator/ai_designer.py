import re
import random
import requests
from pathlib import Path
from typing import Optional

FALLBACK_CSS = """
/* Reset & Base */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #0a0e1a;
  color: #ffffff;
  line-height: 1.6;
  min-height: 100vh;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

/* Header */
header {
  text-align: center;
  padding: 40px 0;
  margin-bottom: 40px;
}

header h1 {
  font-size: 3rem;
  font-weight: 800;
  background: linear-gradient(135deg, #9147ff, #3b82f6, #ec4899);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 20px;
}

/* Navigation */
.nav {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-bottom: 40px;
  flex-wrap: wrap;
}

.nav a {
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
  text-decoration: none;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.3s ease;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.nav a:hover {
  background: rgba(145, 71, 255, 0.2);
  border-color: #9147ff;
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(145, 71, 255, 0.3);
}

.nav a.active {
  background: linear-gradient(135deg, #9147ff, #3b82f6);
  border-color: transparent;
}

/* Matches Grid */
.matches-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

/* Match Card */
.match-card {
  background: #1a1a24;
  border-radius: 16px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.match-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 40px rgba(145, 71, 255, 0.2);
  border-color: rgba(145, 71, 255, 0.3);
}

/* Game Badge */
.game {
  display: inline-block;
  padding: 6px 12px;
  background: linear-gradient(135deg, #9147ff, #3b82f6);
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 12px;
}

/* Tournament */
.tournament {
  color: #b0b0c0;
  font-size: 0.875rem;
  margin-bottom: 16px;
}

/* Teams */
.teams {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 16px;
}

.team {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}

.team img,
.team-placeholder {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  object-fit: cover;
}

.team-placeholder {
  background: rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
}

.team-name {
  font-weight: 600;
  font-size: 1rem;
}

.vs {
  color: #9e9e9e;
  font-weight: 700;
  font-size: 1.25rem;
}

.score {
  font-size: 1.75rem;
  font-weight: 800;
  color: #fff;
}

/* Match Info */
.match-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 0.875rem;
  color: #b0b0c0;
}

/* Status */
.status {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.status.running {
  background: rgba(255, 77, 77, 0.2);
  color: #ff4d4d;
  animation: pulse 2s ease-in-out infinite;
}

.status.finished {
  background: rgba(76, 175, 80, 0.2);
  color: #4caf50;
}

.status.canceled {
  background: rgba(158, 158, 158, 0.2);
  color: #9e9e9e;
}

.status:not(.running):not(.finished):not(.canceled) {
  background: rgba(255, 152, 0, 0.2);
  color: #ff9800;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #9e9e9e;
}

.empty-state .icon {
  font-size: 4rem;
  margin-bottom: 16px;
}

.empty-state h3 {
  font-size: 1.5rem;
  margin-bottom: 8px;
}

.footer {
  text-align: center;
  padding: 40px 0;
  color: var(--text-secondary);
  margin-top: 60px;
}

/* Анимации */
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* Адаптивность */
@media (max-width: 768px) {
  header h1 {
    font-size: 2rem;
  }

  .nav {
    flex-direction: column;
    align-items: center;
  }

  .nav a {
    width: 100%;
    max-width: 200px;
  }

  .matches-grid {
    grid-template-columns: 1fr;
  }

  .teams {
    flex-direction: column;
    gap: 15px;
  }

  .vs {
    padding: 0;
  }
}
"""


class AIDesigner:
    def __init__(self, api_key: str, model_name: str = "openai/gpt-4o", logger=None):
        self.api_key = api_key
        self.model_name = model_name
        self.logger = logger

    def generate_css(self, template_path: str) -> Optional[str]:
        if not self.api_key:
            if self.logger:
                self.logger.warning("API ключ не задан, пропускаем генерацию дизайна")
            return None

        template_path = Path(template_path)
        if not template_path.exists():
            if self.logger:
                self.logger.error(f"Шаблон не найден: {template_path}")
            return None

        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()

        style_pattern = r"<style>(.*?)</style>"
        match = re.search(style_pattern, template_content, re.DOTALL)
        existing_css = match.group(1).strip() if match else "/* нет стилей */"

        prompt = self._build_prompt(existing_css)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.9,
            "max_tokens": 8000
        }

        if self.logger:
            self.logger.info(f"Отправка запроса к AI API для генерации CSS (модель: {self.model_name})")
            self.logger.debug(f"Длина промпта: {len(prompt)} символов")

        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=60
            )
            if response.status_code != 200:
                if self.logger:
                    self.logger.error(f"Ошибка API: {response.status_code}, ответ: {response.text[:200]}")
                return None

            result = response.json()
            
            if self.logger:
                self.logger.debug(f"Полный ответ API: {result}")
                if "choices" in result and len(result["choices"]) > 0:
                    finish_reason = result["choices"][0].get("finish_reason", "unknown")
                    self.logger.info(f"Finish reason: {finish_reason}")
            
            if "choices" not in result or len(result["choices"]) == 0:
                if self.logger:
                    self.logger.error(f"API вернул пустой choices: {result}")
                return FALLBACK_CSS

            message_content = result["choices"][0]["message"]["content"]
            
            if self.logger:
                self.logger.debug(f"Сырой content от AI (первые 500 символов): {message_content[:500] if message_content else 'ПУСТО'}")
            
            new_css = message_content.strip() if message_content else ""
            
            new_css = re.sub(r"^```(?:css)?\n", "", new_css, flags=re.MULTILINE)
            new_css = re.sub(r"\n```$", "", new_css, flags=re.MULTILINE)
            
            if self.logger:
                self.logger.success(f"Дизайн сгенерирован: {len(new_css)} символов")

            # Проверка качества CSS
            if not new_css or len(new_css) < 100:
                if self.logger:
                    self.logger.warning("AI вернул пустой ответ, используем фолбэк CSS")
                return FALLBACK_CSS

            # Проверяем наличие ключевых стилей для карточек
            required_patterns = ['.match-card', '.game', '.team', '.status']
            missing_patterns = [p for p in required_patterns if p not in new_css]

            if missing_patterns:
                if self.logger:
                    self.logger.warning(f"CSS неполный, отсутствуют стили для: {', '.join(missing_patterns)}, используем фолбэк CSS")
                return FALLBACK_CSS

            return new_css

        except Exception as e:
            if self.logger:
                self.logger.error(f"Ошибка при генерации дизайна: {e}")
            return FALLBACK_CSS

    def _build_prompt(self, existing_css: str) -> str:
        return f"""
Ты — профессиональный CSS-дизайнер для киберспортивного портала. Создай ПОЛНЫЙ CSS для сайта с матчами.

**ПРАВИЛА ДЛЯ РАЗНООБРАЗИЯ (выбери один из вариантов СЛУЧАЙНО):**
- Вариант А: Cyberpunk - неоновые акценты (#00f0ff, #ff00ff), тёмный фон (#0a0a0a), glow-эффекты, angular corners
- Вариант Б: Minimal - чистый дизайн (#1a1a2e, #16213e), мягкие тени, много белого пространства, border-radius 16px
- Вариант В: Gaming - агрессивный стиль (#ff0000, #ff6600), градиенты, angular corners, hover-эффекты
- Вариант Г: Glassmorphism - размытие, полупрозрачность (rgba(255,255,255,0.1)), градиентные подложки, backdrop-filter: blur
- Вариант Д: Retro - пиксельные шрифты (Press Start 2P), ретро-цвета (#00ff00, #ff00ff), битовость, neon
- Вариант Е: Nature - зелёные оттенки (#2d5a27, #4a7c43), органичные формы, мягкие градиенты
- Вариант Ж: Space - космические градиенты (#0f0c29, #302b63, #24243e), звёзды, glow, deep dark

**ОБЯЗАТЕЛЬНЫЕ стили для классов:**

1. **Базовые стили:**
   - body: тёмный фон (твой выбор оттенка), шрифт Inter или system-ui, цвет текста #ffffff или #e0e0e0
   - .container: max-width 1200px, центрирование, padding 20px
   - header h1: креативный градиент (минимум 2 цвета), -webkit-background-clip: text, font-size 2.5-3rem

2. **Навигация .nav:**
   - flex, gap 15px, уникальный стиль кнопок (border-radius 8-16px)
   - .nav a.active: яркий акцент (заливка или обводка)
   - hover: эффект по твоему выбору (scale 1.05, shadow, glow, border)

3. **Сетка .matches-grid:**
   - display: grid, repeat(auto-fill, minmax(350px, 1fr)), gap: 20-30px

4. **Карточка матча .match-card:**
   - уникальный фон (градиент, паттерн или твое решение)
   - border-radius: 12-20px, padding: 20-25px
   - hover: креативный эффект (lift translateY(-5px), glow, rotate, border animation)
   - border или box-shadow по твоему стилю

5. **Внутри карточки:**
   - .game: бейдж с градиентом, uppercase, bold, font-size 0.75rem
   - .tournament: мелкий текст, цвет #b0b0c0, font-size 0.875rem
   - .teams: flex, justify-between, align-center, gap 20px
   - .team: flex, gap: 10-15px, flex 1
   - .team img: 50-60px, border-radius 50% или square по стилю
   - .team-placeholder: 50-60px, фон с паттерном или градиент
   - .team-name: font-weight 600, цвет по твоему выбору
   - .vs: креативный дизайн (круг, градиент, иконка), font-size 1.25rem
   - .score: крупный текст (1.75-2rem), font-weight 800, цвет акцента
   - .match-info: flex, justify-between, border-top, padding-top 16px

6. **Статусы .status:**
   - .status.running: фон rgba(255,77,77,0.2), цвет #ff4d4d, animation pulse/glow
   - .status.finished: фон rgba(76,175,80,0.2), цвет #4caf50
   - .status.canceled: фон rgba(158,158,158,0.2), цвет #9e9e9e
   - .status:not(.running):not(.finished):not(.canceled): фон rgba(255,152,0,0.2), цвет #ff9800

7. **Пустое состояние .empty-state:**
   - text-align center, padding 60px 20px
   - .empty-state .icon: font-size 4rem, уникальный цвет
   - .empty-state h3: font-size 1.5rem

8. **Подвал .footer:**
   - text-align center, padding 40px 0, уникальный фон

9. **Анимации:**
   - @keyframes pulse или glow для LIVE
   - hover-эффекты для карточек (transition 0.3s)
   - smooth transitions

10. **Адаптивность @media (max-width: 768px):**
    - .matches-grid: grid-template-columns 1fr
    - .teams: flex-direction column, gap 15px
    - .nav: flex-direction column или scroll

**Требования:**
- Верни ТОЛЬКО CSS (без ```css, без комментариев в начале)
- НЕ обрезай ответ — сгенерируй ВСЕ стили
- Используй CSS переменные для цветов (например, --primary, --accent, --bg)
- ДОБАВЬ креативные эффекты: gradients, shadows, animations, transitions, backdrop-filter
- Сделай дизайн уникальным и современным
- Используй box-shadow для глубины
- Добавь hover-эффекты на все интерактивные элементы

Текущий CSS (игнорируй):
{existing_css if existing_css else "/* пусто */"}
"""
