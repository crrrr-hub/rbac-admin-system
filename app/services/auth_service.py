"""认证服务：登录校验、防爆破、会话构建。"""
import time

from sqlmodel import Session, select

from app.core.config import settings
from app.models.manager import Manager
from app.models.role import Role
from app.utils.crypto import verify_password
from app.services.permission_service import build_menu, get_user_urls

# 登录失败计数与锁定缓存：key -> {"count": int, "lock_until": float}
_LOGIN_FAIL_CACHE: dict[str, dict] = {}


def _clean_fail_cache() -> None:
    now = time.time()
    expired = [k for k, v in _LOGIN_FAIL_CACHE.items() if v["lock_until"] and v["lock_until"] < now]
    for k in expired:
        _LOGIN_FAIL_CACHE.pop(k, None)


def check_lock(username: str, ip: str) -> str | None:
    """检查是否处于锁定状态。返回剩余秒数或 None。"""
    _clean_fail_cache()
    for key in (f"ip:{ip}", f"user:{username}"):
        item = _LOGIN_FAIL_CACHE.get(key)
        if item and item["lock_until"] > time.time():
            remain = int(item["lock_until"] - time.time()) + 1
            return f"尝试次数过多，请 {remain} 秒后重试"
    return None


def record_fail(username: str, ip: str) -> None:
    """记录一次登录失败；达到阈值后锁定 60 秒。"""
    for key in (f"ip:{ip}", f"user:{username}"):
        item = _LOGIN_FAIL_CACHE.setdefault(
            key, {"count": 0, "lock_until": 0}
        )
        item["count"] += 1
        if item["count"] >= settings.LOGIN_MAX_FAIL:
            item["lock_until"] = time.time() + settings.LOGIN_LOCK_SECONDS
            item["count"] = 0


def clear_fail(username: str, ip: str) -> None:
    """登录成功后清除失败记录。"""
    _LOGIN_FAIL_CACHE.pop(f"ip:{ip}", None)
    _LOGIN_FAIL_CACHE.pop(f"user:{username}", None)


def authenticate(session: Session, username: str, password: str):
    """校验用户名密码与账号/角色状态。

    返回 (manager, error_msg)：成功时 error_msg 为空。
    失败提示统一"用户名或密码错误"，不泄露账号存在性。
    """
    manager = session.exec(
        select(Manager).where(Manager.username == username)
    ).first()
    if not manager:
        return None, "用户名或密码错误"
    if not verify_password(password, manager.password):
        return None, "用户名或密码错误"
    if manager.status != 1:
        return None, "账号已被禁用，请联系管理员"
    role = None
    if manager.role_id:
        role = session.get(Role, manager.role_id)
    if role and role.status != 1:
        return None, "所属角色已被禁用"
    return manager, ""


def build_session_payload(session: Session, manager: Manager) -> dict:
    """登录成功后构建写入 Session 的数据。"""
    urls = None if manager.is_super == 1 else get_user_urls(session, manager)
    menu = build_menu(session, manager)
    return {
        "user_id": manager.id,
        "username": manager.username,
        "role_id": manager.role_id,
        "is_super": manager.is_super,
        "urls": urls,
        "menu": menu,
    }
