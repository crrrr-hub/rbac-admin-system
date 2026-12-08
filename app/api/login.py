"""登录/退出/验证码接口（FR-001）。"""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response
from sqlmodel import Session

from app.core.config import settings
from app.core.db import get_session
from app.core.deps import render
from app.core.security import log_action
from app.services.auth_service import (
    authenticate,
    build_session_payload,
    check_lock,
    clear_fail,
    record_fail,
)
from app.utils.captcha import generate_captcha, verify_captcha

router = APIRouter()


@router.get("/login")
async def login_page(request: Request):
    """渲染登录页。已登录用户跳转首页。"""
    if request.session.get("user_id"):
        return RedirectResponse("/", status_code=302)
    return render(
        request,
        "login.html",
        {"error": "", "username": "", "locked": False},
    )


@router.get("/captcha")
async def captcha(request: Request):
    """生成图片验证码，写入内存缓存并通过 Cookie 关联。"""
    captcha_id, img_bytes = generate_captcha()
    response = Response(content=img_bytes, media_type="image/png")
    response.set_cookie(
        "captcha_id",
        captcha_id,
        max_age=settings.CAPTCHA_EXPIRE,
        httponly=True,
        samesite="lax",
    )
    return response


@router.post("/login")
async def do_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    captcha_code: str = Form(alias="captcha"),
    session: Session = Depends(get_session),
):
    """登录提交：校验顺序 验证码 → 用户名 → 密码 → 状态（FR-001-F5）。"""
    ip = request.client.host if request.client else "unknown"

    # 1. 防爆破检查（AC-005）
    locked = check_lock(username, ip)
    if locked:
        return render(
            request,
            "login.html",
            {"error": locked, "username": username, "locked": True},
        )

    # 2. 验证码校验（AC-002/AC-003/AC-008）
    captcha_id = request.cookies.get("captcha_id")
    ok, msg = verify_captcha(captcha_id, captcha_code)
    if not ok:
        log_action("登录失败-验证码", username or ip, msg)
        return render(
            request,
            "login.html",
            {"error": msg, "username": username, "locked": False},
        )

    # 3. 用户名密码与状态校验
    manager, error = authenticate(session, username, password)
    if not manager:
        record_fail(username, ip)
        log_action("登录失败", username, error)
        return render(
            request,
            "login.html",
            {"error": error, "username": username, "locked": False},
        )

    # 4. 登录成功：写入会话
    payload = build_session_payload(session, manager)
    request.session.clear()
    request.session.update(payload)
    clear_fail(username, ip)
    log_action("登录成功", manager.username, f"id={manager.id} role_id={manager.role_id}")
    return RedirectResponse("/", status_code=302)


@router.get("/logout")
async def logout(request: Request):
    """退出登录：销毁 Session（AC-007）。"""
    username = request.session.get("username", "")
    request.session.clear()
    log_action("退出登录", username)
    return RedirectResponse("/login", status_code=302)
