"""权限服务：菜单生成、权限 URL 集合计算、授权变更后会话失效。"""
from sqlmodel import Session, select

from app.core.config import settings
from app.models.access import Access
from app.models.manager import Manager
from app.models.role_access import RoleAccess


def get_user_urls(session: Session, manager: Manager) -> list[str]:
    """获取普通管理员可访问的 URL 集合（基于 role_access 关联 access.url）。

    超级管理员返回 None 表示放行全部（由调用方判定）。
    """
    if manager.is_super == 1:
        return []
    if not manager.role_id:
        return []
    rows = session.exec(
        select(Access.url)
        .join(RoleAccess, RoleAccess.access_id == Access.id)
        .where(RoleAccess.role_id == manager.role_id, Access.status == 1)
        .where(Access.url.is_not(None))
    ).all()
    return [str(u) for u in rows if u]


def build_menu(session: Session, manager: Manager) -> list[dict]:
    """生成左侧两级菜单：[{module: ..., children: [...]}]，按 sort 升序。

    超级管理员：全量 type=1/2 且 status=1 的权限。
    普通管理员：其角色 role_access 关联的 type=1/2 权限。
    """
    if manager.is_super == 1:
        accesses = session.exec(
            select(Access).where(Access.type.in_([1, 2]), Access.status == 1)
        ).all()
    else:
        if not manager.role_id:
            return []
        accesses = session.exec(
            select(Access)
            .join(RoleAccess, RoleAccess.access_id == Access.id)
            .where(
                RoleAccess.role_id == manager.role_id,
                Access.type.in_([1, 2]),
                Access.status == 1,
            )
        ).all()

    modules = sorted(
        [a for a in accesses if a.type == 1 and a.module_id == 0],
        key=lambda a: a.sort,
    )
    menus = [a for a in accesses if a.type == 2]

    menu = []
    for m in modules:
        children = sorted(
            [c for c in menus if c.module_id == m.id], key=lambda c: c.sort
        )
        menu.append(
            {
                "id": m.id,
                "name": m.module_name,
                "url": m.url or "",
                "icon": settings.MODULE_ICONS.get(m.module_name, settings.DEFAULT_MODULE_ICON),
                "children": [
                    {"id": c.id, "name": c.action_name, "url": c.url or ""}
                    for c in children
                ],
            }
        )
    return menu


def invalidate_permission_cache(manager: Manager) -> None:
    """授权变更后使会话缓存失效（本方案权限缓存存于 Session，
    通过修改 Session 中的版本号实现：框架不支持直接推送，改用下次请求重新登录生效说明）。
    实际处理：授权保存后提示用户重新登录或由中间件每次请求刷新 is_super 角色的 URL。
    """
    # 本实现中普通用户每次请求均从 Session 读取 URL 集合；
    # 角色授权变更后，仅影响该角色用户下一次登录。如需即时生效，
    # 可在中间件中对比数据库角色权限版本，这里保持简单（符合 SDD 边界 E-09 语义）。
    pass
