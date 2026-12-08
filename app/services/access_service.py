"""权限业务：树形列表、增删改、级联清理。"""
import time

from sqlmodel import Session, select

from app.models.access import Access
from app.models.role_access import RoleAccess


class AccessService:
    @staticmethod
    def build_tree(session: Session) -> list[dict]:
        """权限树形表格数据：模块(type=1) → 菜单(type=2) → 操作(type=3)。

        rbac.sql 中操作级权限的 module_id 指向其所属模块（type=1），
        而非菜单 id；因此操作归属菜单采用「同模块 + URL 前缀匹配」：
        操作 url 以菜单 url 开头（如 manager/edit → 菜单 manager）。
        未归属到任何菜单的操作直接挂载到模块下，避免遗漏（AC-034）。
        """
        accesses = session.exec(
            select(Access).order_by(Access.sort, Access.id)
        ).all()
        modules = [a for a in accesses if a.type == 1 and a.module_id == 0]
        menus = [a for a in accesses if a.type == 2]
        actions = [a for a in accesses if a.type == 3]

        tree = []
        for m in modules:
            m_children = []
            m_actions = [a for a in actions if a.module_id == m.id]
            matched_ids = set()
            for c in [x for x in menus if x.module_id == m.id]:
                c_children = [
                    AccessService._to_dict(a)
                    for a in m_actions
                    if c.url and a.url and (a.url == c.url or a.url.startswith(c.url + "/"))
                ]
                matched_ids.update(a["id"] for a in c_children)
                m_children.append(AccessService._to_dict(c, children=c_children))
            # 未归属到菜单的操作直接挂在模块下
            for a in m_actions:
                if a.id not in matched_ids:
                    m_children.append(AccessService._to_dict(a))
            tree.append(AccessService._to_dict(m, children=m_children))
        return tree

    @staticmethod
    def _to_dict(a: Access, children: list | None = None) -> dict:
        return {
            "id": a.id,
            "module_name": a.module_name,
            "type": a.type,
            "action_name": a.action_name or "",
            "url": a.url or "",
            "module_id": a.module_id,
            "sort": a.sort,
            "description": a.description or "",
            "status": a.status,
            "children": children or [],
        }

    @staticmethod
    def validate(session: Session, type_: int, module_id: int, module_name: str,
                 action_name: str, url: str, sort: int, description: str) -> str | None:
        """新增/编辑权限的字段校验。"""
        if type_ not in (1, 2, 3):
            return "请选择正确的权限类型"
        if type_ == 1:
            if not module_name.strip():
                return "请输入模块名称"
        else:
            if not action_name.strip():
                return "请输入权限名称"
        if type_ == 3 and not url.strip():
            return "操作类型必须填写 URL"
        if type_ != 1 and module_id <= 0:
            return "请选择上级模块"
        if sort is None or sort < 0:
            return "排序必须为不小于 0 的整数"
        if description and len(description) > 255:
            return "描述长度不能超过 255 字"
        return None

    @staticmethod
    def create_access(session: Session, type_: int, module_id: int, module_name: str,
                      action_name: str, url: str, sort: int, description: str, status: int) -> tuple[Access | None, str | None]:
        err = AccessService.validate(session, type_, module_id, module_name,
                                     action_name, url, sort, description)
        if err:
            return None, err
        # type=1 时 module_id 强制为 0（AC-042）
        if type_ == 1:
            module_id = 0
        access = Access(
            module_name=module_name.strip() if type_ == 1 else module_name,
            type=type_,
            action_name=action_name.strip() or None,
            url=url.strip() or None,
            module_id=module_id,
            sort=int(sort) if sort else 100,
            description=description.strip() or None,
            add_time=int(time.time()),
            status=status if status in (0, 1) else 1,
        )
        session.add(access)
        session.commit()
        session.refresh(access)
        return access, None

    @staticmethod
    def update_access(session: Session, access: Access, type_: int, module_id: int,
                      module_name: str, action_name: str, url: str, sort: int,
                      description: str, status: int) -> tuple[Access, str | None]:
        err = AccessService.validate(session, type_, module_id, module_name,
                                     action_name, url, sort, description)
        if err:
            return access, err
        if type_ == 1:
            module_id = 0
        access.type = type_
        access.module_id = module_id
        access.module_name = module_name.strip()
        access.action_name = action_name.strip() or None
        access.url = url.strip() or None
        access.sort = int(sort) if sort else 100
        access.description = description.strip() or None
        access.status = status if status in (0, 1) else access.status
        session.add(access)
        session.commit()
        session.refresh(access)
        return access, None

    @staticmethod
    def delete_access(session: Session, access: Access) -> tuple[bool, str]:
        """删除权限：有子级时禁止；删除时级联清理 role_access。"""
        children = session.exec(
            select(Access).where(Access.module_id == access.id)
        ).all()
        if children:
            return False, "请先删除其子级权限"
        for ra in session.exec(select(RoleAccess).where(RoleAccess.access_id == access.id)).all():
            session.delete(ra)
        session.delete(access)
        session.commit()
        return True, ""

    @staticmethod
    def affected_roles(session: Session, access_id: int) -> list[str]:
        """返回授权了指定权限的角色名列表（URL 修改时前端提示）。"""
        from app.models.role import Role

        rows = session.exec(
            select(Role.title)
            .join(RoleAccess, RoleAccess.role_id == Role.id)
            .where(RoleAccess.access_id == access_id)
        ).all()
        return [r for r in rows]
