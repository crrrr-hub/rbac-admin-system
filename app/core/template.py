"""Jinja2 模板环境（集中管理）。"""
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.utils.pagination import format_time

templates = Jinja2Templates(directory=str(settings.TEMPLATE_DIR))
templates.env.filters["fmt_time"] = format_time
