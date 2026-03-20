from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from ai_seo_platform.api.router import api_router
from ai_seo_platform.core.logging import configure_logging
from ai_seo_platform.core.settings import get_settings

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name, debug=settings.debug)
app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/health", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/app", response_class=HTMLResponse, tags=["ui"])
def internal_app() -> str:
    ui_path = Path(__file__).resolve().parent / "ui" / "index.html"
    return ui_path.read_text(encoding="utf-8")
