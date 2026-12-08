"""RBAC 权限管理系统应用入口。

启动：uvicorn main:app --reload
"""
from fastapi import Depends, FastAPI, Request
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, func, select
from starlette.middleware.sessions import SessionMiddleware

from app.api import access, focus, login, manager, role
from app.core.config import settings
from app.core.db import get_session
from app.core.deps import AuthMiddleware, render
from app.core.template import templates
from app.models.access import Access
from app.models.focus import Focus
from app.models.manager import Manager
from app.models.role import Role

app = FastAPI(title="RBAC 权限管理系统", docs_url=None, redoc_url=None, openapi_url=None)

# ---------- 中间件（后添加的最外层先执行） ----------
# SessionMiddleware 需先于 AuthMiddleware 执行，故最后注册
app.add_middleware(AuthMiddleware)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    max_age=settings.SESSION_MAX_AGE,
    same_site="lax",
)

# ---------- 静态资源 ----------
app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")

# ---------- 路由 ----------
app.include_router(login.router)
app.include_router(manager.router)
app.include_router(role.router)
app.include_router(access.router)
app.include_router(focus.router)


@app.get("/")
def index(request: Request, session: Session = Depends(get_session)):
    """后台首页（仪表盘）。"""
    manager_count = session.exec(select(func.count()).select_from(Manager)).one()
    role_count = session.exec(select(func.count()).select_from(Role)).one()
    access_count = session.exec(select(func.count()).select_from(Access)).one()
    focus_count = session.exec(select(func.count()).select_from(Focus)).one()
    return render(
        request,
        "index.html",
        {
            "stats": {
                "manager": manager_count,
                "role": role_count,
                "access": access_count,
                "focus": focus_count,
            }
        },
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """统一 404 友好页面（NFR-A3）。"""
    return render(request, "error/404.html", {}, status_code=404)
