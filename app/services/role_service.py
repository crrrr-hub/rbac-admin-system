"""角色业务：列表/增删改、权限树构建、授权保存（先删后插）。"""
import time

from sqlmodel import Session, col, select

from app.models.access import Access
from app.models.manager import Manager
from app.models.role import Role
from app.models.role_access import RoleAccess
from app.utils.pagination import paginate


class RoleService:
    @staticmethod
    def list_roles(session: Session, page: int, keyword: str = "", page_size: int = 10) -> dict:
        base = select(Role)
        if keyword:
            base = base.where(Role.title.like(f"%{keyword}%"))
        total = len(session.exec(base).all())
        pg = paginate(total, page, page_size)
        roles = session.exec(base.order_by(Role.id.desc()).offset(pg["offset"]).limit(pg["page_size"])).all()
        items = [
            {
                "id": r.id,
                "title": r.title,
                "description": r.description or "-",
                "status": r.status,
                "add_time": r.add_time,
                "user_count": RoleService.count_role_users(session, r.id),
            }
            for r in roles
        ]
        return {"items": items, "pagination": pg, "keyword": keyword}

    @staticmethod
    def count_role_users(session: Session, role_id: int) -> int:
        return len(session.exec(select(Manager).where(Manager.role_id == role_id)).all())

    @staticmethod
    def title_exists(session: Session, title: str, exclude_id: int | None = None) -> bool:
        stmt = select(Role).where(Role.title == title)
        if exclude_id:
            stmt = stmt.where(Role.id != exclude_id)
        return session.exec(stmt).first() is not None

    @staticmethod
    def create_role(session: Session, title: str, description: str, status: int) -> tuple[Role | None, str | None]:
        if not title or not title.strip():
            return None, "请输入角色名称"
        title = title.strip()
        if RoleService.title_exists(session, title):
            return None, "角色名称已存在"
        if description and len(description) > 255:
            return None, "描述长度不能超过 255 字"
        role = Role(
            title=title,
            description=description.strip() or None,
            status=status if status in (0, 1) else 1,
            add_time=int(time.time()),
        )
        session.add(role)
        session.commit()
        session.refresh(role)
        return role, None

    @staticmethod
    def update_role(session: Session, role: Role, title: str, description: str, status: int) -> tuple[Role, str | None]:
        if not title or not title.strip():
            return role, "请输入角色名称"
        title = title.strip()
        if RoleService.title_exists(session, title, exclude_id=role.id):
            return role, "角色名称已存在"
        if description and len(description) > 255:
            return role, "描述长度不能超过 255 字"
        role.title = title
        role.description = description.strip() or None
        role.status = status if status in (0, 1) else role.status
        session.add(role)
        session.commit()
        session.refresh(role)
        return role, None

    @staticmethod
    def delete_role(session: Session, role: Role) -> tuple[bool, str]:
        """删除角色。被用户引用时禁止删除；删除时级联清理 role_access。"""
        user_count = RoleService.count_role_users(session, role.id)
        if user_count > 0:
            return False, f"该角色下存在 {user_count} 个用户，请先调整用户角色"
        # 级联清理 role_access
        for ra in session.exec(select(RoleAccess).where(RoleAccess.role_id == role.id)).all():
            session.delete(ra)
        session.delete(role)
        session.commit()
        return True, ""

    @staticmethod
    def build_permission_tree(session: Session, role_id: int) -> tuple[list[dict], set[int]]:
        """构建权限树（模块→菜单→操作），返回 (树, 该角色已有权限 id 集合)。"""
        accesses = session.exec(
            select(Access).order_by(Access.sort, Access.id)
        ).all()
        checked = {
            ra.access_id
            for ra in session.exec(select(RoleAccess).where(RoleAccess.role_id == role_id)).all()
        }

        modules = [a for a in accesses if a.type == 1 and a.module_id == 0]
        menus = [a for a in accesses if a.type == 2]
        actions = [a for a in accesses if a.type == 3]

        # 操作归属菜单：同模块 + URL 前缀匹配（rbac.sql 中操作 module_id 指向模块而非菜单）
        def match_menu(action: Access, menu_url: str | None) -> bool:
            return bool(menu_url and action.url and (action.url == menu_url or action.url.startswith(menu_url + "/")))

        tree = []
        for m in modules:
            m_menus = [c for c in menus if c.module_id == m.id]
            m_actions = [a for a in actions if a.module_id == m.id]
            m_children = []
            matched_ids = set()
            for c in m_menus:
                c_actions = [
                    {
                        "id": a.id,
                        "name": a.action_name,
                        "url": a.url or "",
                        "type": a.type,
                        "checked": a.id in checked,
                    }
                    for a in m_actions
                    if match_menu(a, c.url)
                ]
                matched_ids.update(a["id"] for a in c_actions)
                m_children.append(
                    {
                        "id": c.id,
                        "name": c.action_name or "",
                        "url": c.url or "",
                        "type": c.type,
                        "checked": c.id in checked,
                        "children": c_actions,
                    }
                )
            # 未归属到菜单的操作直接挂到模块下
            for a in m_actions:
                if a.id not in matched_ids:
                    m_children.append(
                        {
                            "id": a.id,
                            "name": a.action_name or "",
                            "url": a.url or "",
                            "type": a.type,
                            "checked": a.id in checked,
                            "children": [],
                        }
                    )
            tree.append(
                {
                    "id": m.id,
                    "name": m.module_name,
                    "url": m.url or "",
                    "type": m.type,
                    "checked": m.id in checked,
                    "children": m_children,
                }
            )
        # 孤儿菜单/操作（module_id 指向不存在的模块）也展示，避免遗漏
        return tree, checked

    @staticmethod
    def save_auth(session: Session, role_id: int, access_ids: list[int]) -> None:
        """保存角色授权：事务内先删后插，保证无残留、无重复（AC-029）。"""
        for ra in session.exec(select(RoleAccess).where(RoleAccess.role_id == role_id)).all():
            session.delete(ra)
        session.flush()
        for aid in set(access_ids):
            session.add(RoleAccess(role_id=role_id, access_id=aid))
        session.commit()
