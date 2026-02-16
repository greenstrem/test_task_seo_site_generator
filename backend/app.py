import uuid
import os
import shutil
import zipfile
from io import BytesIO
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import StreamingResponse, JSONResponse
from redis import Redis
from rq import Queue
from rq.job import Job
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv

from logger import cyber_log
from tasks import generate_site_task, regenerate_css_task
from config_manager import SEOConfig, SiteConfig
from models import (
    SEOConfigModel, SiteConfigModel, SEOPageUpdate,
    TaskStatusResponse
)

load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

redis_conn = Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)
task_queue = Queue("cyber_tasks", connection=redis_conn)

seo_config = SEOConfig()
site_config = SiteConfig()

PUBLIC_DIR = Path("/app/public")


@asynccontextmanager
async def lifespan(app: FastAPI):
    cyber_log.info("Запуск FastAPI приложения")
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    cyber_log.info(f"Директория public: {PUBLIC_DIR}, существует: {PUBLIC_DIR.exists()}")
    yield
    cyber_log.info("Остановка FastAPI приложения")


app = FastAPI(title="CyberScore Config API", version="1.0", lifespan=lifespan)


def get_seo_config() -> SEOConfig:
    return seo_config


def get_site_config() -> SiteConfig:
    return site_config


@app.get("/")
def read_root():
    return {"status": "ok", "message": "CyberScore API is running"}


@app.get("/health")
def health_check():
    try:
        redis_conn.ping()
        return {"status": "healthy", "redis": "connected"}
    except Exception as e:
        cyber_log.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "redis": "disconnected", "error": str(e)}
        )


@app.post("/generate_site", status_code=status.HTTP_202_ACCEPTED)
async def generate_site() -> Dict[str, str]:
    job = task_queue.enqueue(generate_site_task, job_id=str(uuid.uuid4()))
    cyber_log.info(f"Задача на генерацию добавлена в очередь: {job.id}")
    return {"task_id": job.id}


@app.post("/regenerate_css", status_code=status.HTTP_202_ACCEPTED)
async def regenerate_css(page: str = None) -> Dict[str, str]:
    """Перегенерировать CSS для всех страниц или для конкретной страницы"""
    job_id = str(uuid.uuid4())
    if page:
        job = task_queue.enqueue(regenerate_css_task, page, job_id=job_id)
        cyber_log.info(f"Задача на перегенерацию CSS для страницы '{page}' добавлена в очередь: {job.id}")
    else:
        job = task_queue.enqueue(regenerate_css_task, job_id=job_id)
        cyber_log.info(f"Задача на перегенерацию CSS для всех страниц добавлена в очередь: {job.id}")
    return {"task_id": job.id}


@app.post("/generate")
def trigger_generation():
    job = task_queue.enqueue(generate_site_task)
    cyber_log.info(f"Задача на генерацию добавлена в очередь: {job.id}")
    return {
        "status": "queued",
        "job_id": job.id,
        "message": "Generation task queued"
    }


@app.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def task_status(task_id: str):
    try:
        job = Job.fetch(task_id, connection=redis_conn)
    except Exception:
        raise HTTPException(status_code=404, detail="Task not found")

    response = {
        "task_id": job.id,
        "status": job.get_status(),
    }

    if job.is_finished:
        response["result"] = job.result
    elif job.is_failed:
        response["error"] = str(job.exc_info)

    return response


@app.get("/jobs/{job_id}")
def get_job_status(job_id: str):
    job = task_queue.fetch_job(job_id)
    if not job:
        return JSONResponse(
            status_code=404,
            content={"error": "Job not found"}
        )
    
    status = job.get_status()
    result = job.result
    
    return {
        "job_id": job_id,
        "status": status,
        "result": result
    }


@app.get("/seo_config", response_model=SEOConfigModel)
async def get_seo_config():
    return seo_config.read()


@app.put("/seo_config", status_code=status.HTTP_200_OK)
async def update_seo_config(config: SEOConfigModel):
    seo_config.write(config.dict())
    cyber_log.info("SEO конфиг обновлён")
    return {"message": "SEO config updated"}


@app.get("/seo_config/pages/{page_name}")
async def get_seo_page(page_name: str):
    page = seo_config.get_page(page_name)
    if page is None:
        raise HTTPException(status_code=404, detail="Page not found")
    return page


@app.put("/seo_config/pages/{page_name}")
async def update_seo_page(page_name: str, page_update: SEOPageUpdate):
    update_data = {k: v for k, v in page_update.dict().items() if v is not None}
    seo_config.update_page(page_name, update_data)
    cyber_log.info(f"Страница '{page_name}' обновлена")
    return {"message": f"Page '{page_name}' updated"}


@app.delete("/seo_config/pages/{page_name}")
async def delete_seo_page(page_name: str):
    seo_config.delete_page(page_name)
    cyber_log.info(f"Страница '{page_name}' удалена")
    return {"message": f"Page '{page_name}' deleted"}


@app.get("/site_config", response_model=SiteConfigModel)
async def get_site_config():
    return site_config.read()


@app.put("/site_config", status_code=status.HTTP_200_OK)
async def update_site_config(config: SiteConfigModel):
    site_config.write(config.dict())
    cyber_log.info("Конфиг сайта обновлён")
    return {"message": "Site config updated"}


@app.get("/site_config/{field}")
async def get_site_field(field: str):
    value = site_config.get_field(field)
    if value is None:
        raise HTTPException(status_code=404, detail="Field not found")
    return {field: value}


@app.put("/site_config/{field}")
async def update_site_field(field: str, payload: Dict[str, Any]):
    if field not in payload:
        raise HTTPException(status_code=400, detail=f"Field '{field}' must be provided in body")
    site_config.set_field(field, payload[field])
    cyber_log.info(f"Поле '{field}' обновлено")
    return {"message": f"Field '{field}' updated"}


@app.get("/css/{page_name}")
async def get_page_css(page_name: str):
    """Получить CSS для конкретной страницы"""
    html_path = PUBLIC_DIR / f"{page_name}.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="Page not found")

    html_content = html_path.read_text(encoding="utf-8")

    import re
    style_match = re.search(r"<style>(.*?)</style>", html_content, re.DOTALL)
    if not style_match:
        raise HTTPException(status_code=404, detail="CSS not found in page")

    css_content = style_match.group(1).strip()

    return {
        "page": page_name,
        "css_length": len(css_content),
        "css": css_content[:1000] + "..." if len(css_content) > 1000 else css_content
    }


@app.get("/download_public")
async def download_public():
    if not PUBLIC_DIR.exists():
        raise HTTPException(status_code=404, detail="Public directory not found")

    memory_file = BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(PUBLIC_DIR):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(PUBLIC_DIR)
                zf.write(file_path, arcname)

    memory_file.seek(0)

    return StreamingResponse(
        memory_file,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=public.zip"}
    )


@app.delete("/clear_public")
async def clear_public():
    if not PUBLIC_DIR.exists():
        raise HTTPException(status_code=404, detail="Public directory not found")

    for filename in os.listdir(PUBLIC_DIR):
        file_path = PUBLIC_DIR / filename
        try:
            if file_path.is_file() or file_path.is_symlink():
                file_path.unlink()
            elif file_path.is_dir():
                shutil.rmtree(file_path)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to delete {filename}: {str(e)}")

    cyber_log.info("Папка public очищена")
    return {"message": "Public directory cleared"}