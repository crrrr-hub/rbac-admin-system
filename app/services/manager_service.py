"""管理员业务：列表/搜索/分页、增删改、校验。"""
import re
import time

from sqlmodel import Session, col, or_, select

from app.models.access import Access
from app.models.manager import Manager
from app.models.role import Role
from app.models.role_access import RoleAccess
from app.utils.crypto import hash_password, verify_password
from app.utils.pagination import paginate


class ManagerService:
    @staticmethod
    def list_managers(session: Session, page: int, keyword: str = "", page_size: int = 10) -> dict:
        """分页查询管理员，支持按用户名/手机号模糊搜索。"""
        cond = []
        if keyword:
            kw = f"%{keyword}%"
            cond.append(
                or_(Manager.username.like(kw), Manager.mobile.like(kw))
            )
        base = select(Manager)
        if cond:
            base = base.where(*cond)
        total = len(session.exec(base).all())

        pg = paginate(total, page, page_size)
        managers = session.exec(
            base.order_by(Manager.id.desc()).offset(pg["offset"]).limit(pg["page_size"])
        ).all()

        role_ids = [m.role_id for m in managers if m.role_id]
        roles = {r.id: r for r in session.exec(select(Role).where(col(Role.id).in_(role_ids))).all()} if role_ids else {}

        items = []
        for m in managers:
            items.append(
                {
                    "id": m.id,
                    "username": m.username,
                    "mobile": m.mobile or "-",
                    "email": m.email or "-",
                    "role_name": roles.get(m.role_id).title if m.role_id and roles.get(m.role_id) else "-",
                    "role_id": m.role_id,
                    "status": m.status,
                    "is_super": m.is_super,
                    "add_time": m.add_time,
                }
            )
        return {"items": items, "pagination": pg, "keyword": keyword}

    @staticmethod
    def get_enabled_roles(session: Session) -> list[Role]:
        """下拉框使用：启用状态的角色。"""
        return session.exec(select(Role).where(Role.status == 1).order_by(Role.id)).all()

    @staticmethod
    def username_exists(session: Session, username: str, exclude_id: int | None = None) -> bool:
        stmt = select(Manager).where(Manager.username == username)
        if exclude_id:
            stmt = stmt.where(Manager.id != exclude_id)
        return session.exec(stmt).first() is not None

    @staticmethod
    def validate_mobile(mobile: str, is_new: bool = True) -> str | None:
        """手机号校验。新增强制 11 位；编辑对历史数据放宽 9~11 位（边界 E-06）。"""
        if not mobile:
            return "请输入手机号"
        if is_new:
            if not re.fullmatch(r"1\d{10}", mobile):
                return "手机号格式不正确"
        else:
            if not re.fullmatch(r"1\d{8,10}", mobile):
                return "手机号格式不正确"
        return None

    @staticmethod
    def validate_email(email: str) -> str | None:
        """邮箱校验（选填）。"""
        if not email:
            return None
        if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email):
            return "邮箱格式不正确"
        return None

    @staticmethod
    def create_manager(
        session: Session,
        username: str,
        password: str,
        mobile: str,
        email: str,
        role_id: int,
        status: int,
    ) -> tuple[Manager | None, str | None]:
        """新增管理员。返回 (对象, 错误信息)。"""
        if not username or not username.strip():
            return None, "请输入用户名"
        username = username.strip()
        if ManagerService.username_exists(session, username):
            return None, "用户名已存在"
        if not password or len(password) < 6:
            return None, "密码长度不能少于 6 位"
        if err := ManagerService.validate_mobile(mobile):
            return None, err
        if err := ManagerService.validate_email(email):
            return None, err
        if not role_id:
            return None, "请选择角色"

        manager = Manager(
            username=username,
            password=hash_password(password),
            mobile=mobile.strip() or None,
            email=email.strip() or None,
            role_id=role_id,
            status=status if status in (0, 1) else 1,
            add_time=int(time.time()),
            is_super=0,
        )
        session.add(manager)
        session.commit()
        session.refresh(manager)
        return manager, None

    @staticmethod
    def update_manager(
        session: Session,
        manager: Manager,
        mobile: str,
        email: str,
        role_id: int,
        status: int,
        password: str = "",
    ) -> tuple[Manager, str | None]:
        """编辑管理员。密码留空不修改。"""
        # 历史数据手机号放宽 9~11 位
        if err := ManagerService.validate_mobile(mobile, is_new=False):
            return manager, err
        if err := ManagerService.validate_email(email):
            return manager, err
        if not role_id:
            return manager, "请选择角色"
        if password:
            if len(password) < 6:
                return manager, "密码长度不能少于 6 位"
            manager.password = hash_password(password)
        manager.mobile = mobile.strip() or None
        manager.email = email.strip() or None
        manager.role_id = role_id
        manager.status = status if status in (0, 1) else manager.status
        session.add(manager)
        session.commit()
        session.refresh(manager)
        return manager, None

    @staticmethod
    def delete_manager(session: Session, manager: Manager) -> None:
        """硬删除管理员并清理其 role_access 关联（管理员本身不关联 role_access，仅保留可扩展性）。"""
        session.delete(manager)
        session.commit()
