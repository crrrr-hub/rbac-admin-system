"""依赖与中间件：登录态校验、URL 权限拦截、模板渲染上下文。

请求处理链路（见 SDD 4.4）：
白名单 → 登录态 → is_super 短路 → URL 集合匹配 → 403
"""
from urllib.parse import quote

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import RedirectResponse

from app.core.template import templates

# 白名单：无需登录即可访问
WHITELIST_PATHS = {"/login", "/captcha"}
# 登录即可访问（不参与 URL 权限精确匹配）的路径
LOGIN_ONLY_PATHS = {"/", "/index", "/logout"}


def is_whitelist(path: str) -> bool:
    if path in WHITELIST_PATHS:
        return True
    if path.startswith("/static"):
        return True
    return False


class AuthMiddleware(BaseHTTPMiddleware):
    """登录态 + URL 权限拦截中间件。"""

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # 1. 白名单放行
        if is_whitelist(path):
            return await call_next(request)

        session = request.session
        # 2. 登录态校验
        if not session.get("user_id"):
            # 已登录用户访问 /login 时跳转首页（由路由处理，此处仅兜底）
            if path == "/login":
                return await call_next(request)
            return RedirectResponse("/login", status_code=302)

        # 3. 超级管理员短路放行
        if session.get("is_super"):
            return await call_next(request)

        # 4. 登录即可访问的页面
        if path in LOGIN_ONLY_PATHS:
            return await call_next(request)

        # 5. URL 精确匹配权限集合（access.url，如 "manager/doAdd"）
        urls = set(session.get("urls") or [])
        normalized = path.strip("/")
        if normalized in urls:
            return await call_next(request)

        # 6. 未授权 → 403 页面
        response = templates.TemplateResponse(
            request,
            "error/403.html",
            {"current_path": path},
            status_code=403,
        )
        return response


def build_context(request: Request) -> dict:
    """构建所有页面共享的模板上下文。"""
    session = request.session
    menu = session.get("menu") or []
    current_path = request.url.path

    # 计算当前菜单高亮：定位当前路径所属模块与菜单项
    active_page = current_path.strip("/")
    active_module_id = None
    for m in menu:
        for c in m.get("children", []):
            if c.get("url") == active_page:
                active_module_id = m["id"]
                break
        if active_module_id is not None:
            break

    return {
        "request": request,
        "current_path": current_path,
        "user": {
            "id": session.get("user_id"),
            "username": session.get("username", ""),
            "role_id": session.get("role_id"),
            "is_super": session.get("is_super", 0),
        },
        "is_super": session.get("is_super", 0),
        "menu": menu,
        "active_module_id": active_module_id,
        # perms：is_super=None（全部放行）；普通管理员为可访问 URL 列表
        "perms": None if session.get("is_super") else (session.get("urls") or []),
        # flash 消息（来自重定向 query 参数）
        "msg": request.query_params.get("msg", ""),
    }


def render(request: Request, name: str, context: dict | None = None, status_code: int = 200):
    """统一渲染模板：自动注入用户、菜单、权限等上下文。"""
    ctx = build_context(request)
    if context:
        ctx.update(context)
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)


def redirect(url: str, msg: str | None = None):
    """带 flash 消息的重定向。"""
    if msg:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}msg={quote(msg)}"
    return RedirectResponse(url, status_code=302)


def can(request: Request, url: str) -> bool:
    """判断当前用户是否拥有指定 URL 权限（供路由内使用）。"""
    session = request.session
    if session.get("is_super"):
        return True
    return url in (session.get("urls") or [])
