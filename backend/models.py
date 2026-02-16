from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


# Модель для страницы SEO (пример)
class SEOPage(BaseModel):
    title: str
    description: str
    keywords: str
    og_title: Optional[str] = None
    og_description: Optional[str] = None


# Модель для полного SEO-конфига (может содержать default и pages)
class SEOConfigModel(BaseModel):
    default: Dict[str, str] = Field(default_factory=dict)
    pages: Dict[str, Dict[str, str]] = Field(default_factory=dict)


# Модель для конфигурации сайта
class SiteConfigModel(BaseModel):
    site_name: str
    site_url: str
    static_mode: bool


# Модель для ответа со статусом задачи
class TaskStatusResponse(BaseModel):
    task_id: str
    status: str  # queued, finished, failed
    result: Optional[Any] = None
    error: Optional[str] = None


# Модель для обновления страницы (частичное)
class SEOPageUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[str] = None
    og_title: Optional[str] = None
    og_description: Optional[str] = None
