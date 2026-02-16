"""Клиент для работы с CyberScore API"""
import aiohttp
from typing import Dict, Any, Optional, List
from loguru import logger


class CyberScoreAPI:
    """Клиент API CyberScore"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def get_session(self) -> aiohttp.ClientSession:
        """Получить или создать сессию"""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def close(self) -> None:
        """Закрыть сессию"""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        return_raw: bool = False,
    ) -> Any:
        """Выполнить HTTP-запрос"""
        session = await self.get_session()
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with session.request(
                method,
                url,
                json=data,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                # Для скачивания файлов возвращаем сырой ответ
                if return_raw:
                    if response.status != 200:
                        error_text = await response.text()
                        raise APIError(f"Ошибка {response.status}: {error_text}")
                    return await response.read()
                
                # Для ответов 204 No Content
                if response.status == 204:
                    return {}
                
                # Проверяем Content-Type
                content_type = response.headers.get('Content-Type', '')
                
                # Если это не JSON, пробуем получить текст
                if 'application/json' not in content_type:
                    error_text = await response.text()
                    if response.status >= 400:
                        logger.error(f"API Error {response.status}: {error_text[:200]}")
                        raise APIError(f"{response.status}: {error_text[:200]}")
                    raise APIError(f"Ожидался JSON, получен {content_type}: {error_text[:200]}")
                
                # Парсим JSON
                try:
                    result = await response.json()
                except Exception as e:
                    error_text = await response.text()
                    logger.error(f"Failed to parse JSON: {e}. Response: {error_text[:200]}")
                    raise APIError(f"Ошибка парсинга JSON: {e}")
                
                if response.status >= 400:
                    error_msg = result.get('detail', result.get('error', 'Unknown error'))
                    logger.error(f"API Error {response.status}: {error_msg}")
                    raise APIError(f"{response.status}: {error_msg}")
                
                return result
                
        except aiohttp.ClientError as e:
            logger.error(f"Request failed: {e}")
            raise APIError(f"Ошибка соединения: {e}")
        except APIError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise APIError(f"Неожиданная ошибка: {e}")
    
    async def generate_site(self) -> Dict[str, Any]:
        """Запустить генерацию сайта"""
        return await self._request("POST", "/generate_site")
    
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Получить статус задачи"""
        return await self._request("GET", f"/tasks/{task_id}")
    
    async def get_site_config(self) -> Dict[str, Any]:
        """Получить настройки сайта"""
        return await self._request("GET", "/site_config")
    
    async def update_site_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Обновить настройки сайта"""
        return await self._request("PUT", "/site_config", data=config)
    
    async def update_site_field(self, field: str, value: Any) -> Dict[str, Any]:
        """Обновить отдельное поле настроек сайта"""
        return await self._request("PUT", f"/site_config/{field}", data={field: value})
    
    async def get_seo_config(self) -> Dict[str, Any]:
        """Получить SEO конфигурацию"""
        return await self._request("GET", "/seo_config")
    
    async def update_seo_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Обновить SEO конфигурацию"""
        return await self._request("PUT", "/seo_config", data=config)
    
    async def get_seo_page(self, page_name: str) -> Dict[str, Any]:
        """Получить SEO для конкретной страницы"""
        return await self._request("GET", f"/seo_config/pages/{page_name}")
    
    async def update_seo_page(self, page_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Обновить SEO для конкретной страницы"""
        return await self._request("PUT", f"/seo_config/pages/{page_name}", data=data)
    
    async def delete_seo_page(self, page_name: str) -> Dict[str, Any]:
        """Удалить SEO страницу"""
        return await self._request("DELETE", f"/seo_config/pages/{page_name}")
    
    async def download_public(self) -> bytes:
        """Скачать сайт как ZIP"""
        return await self._request("GET", "/download_public", return_raw=True)
    
    async def clear_public(self) -> Dict[str, Any]:
        """Очистить папку public"""
        return await self._request("DELETE", "/clear_public")


class APIError(Exception):
    """Исключение для ошибок API"""
    pass
