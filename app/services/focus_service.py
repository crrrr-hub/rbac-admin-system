"""轮播图业务：列表/搜索/分页、增删改、校验（FR-006 由占位页升级为完整 CRUD）。"""
import re
import time

from sqlmodel import Session, select

from app.models.focus import Focus
from app.utils.pagination import paginate

# 轮播图类型：1=PC 端轮播，2=移动端轮播
FOCUS_TYPES = {1: "PC 端轮播", 2: "移动端轮播"}


class FocusService:
    @staticmethod
    def list_focus(session: Session, page: int, keyword: str = "", page_size: int = 10) -> dict:
        """分页查询轮播图，支持按标题模糊搜索。"""
        base = select(Focus)
        if keyword:
            base = base.where(Focus.title.like(f"%{keyword}%"))
        total = len(session.exec(base).all())
        pg = paginate(total, page, page_size)
        focus_list = session.exec(
            base.order_by(Focus.sort, Focus.id.desc()).offset(pg["offset"]).limit(pg["page_size"])
        ).all()
        items = [
            {
                "id": f.id,
                "title": f.title or "",
                "focus_type": f.focus_type,
                "focus_type_name": FOCUS_TYPES.get(f.focus_type, "未知"),
                "focus_img": f.focus_img or "",
                "link": f.link or "",
                "sort": f.sort if f.sort is not None else 100,
                "status": f.status,
                "add_time": f.add_time,
            }
            for f in focus_list
        ]
        return {"items": items, "pagination": pg, "keyword": keyword}

    @staticmethod
    def validate_link(link: str) -> str | None:
        """链接校验（选填）：http(s) 绝对地址或站内相对路径。"""
        if not link:
            return None
        if link.startswith(("/static/", "/", "http://", "https://")):
            if len(link) > 255:
                return "链接长度不能超过 255 字"
            return None
        return "链接需以 http://、https:// 或 / 开头"

    @staticmethod
    def create_focus(
        session: Session,
        title: str,
        focus_type: int,
        focus_img: str,
        link: str,
        sort: int,
        status: int,
    ) -> tuple[Focus | None, str | None]:
        """新增轮播图。返回 (对象, 错误信息)。"""
        if not title or not title.strip():
            return None, "请输入轮播图标题"
        title = title.strip()
        if len(title) > 255:
            return None, "标题长度不能超过 255 字"
        if focus_type not in FOCUS_TYPES:
            return None, "请选择正确的轮播类型"
        if err := FocusService.validate_link(link):
            return None, err
        if sort is None or sort < 0:
            return None, "排序必须为不小于 0 的整数"

        focus = Focus(
            title=title,
            focus_type=focus_type,
            focus_img=focus_img.strip() or None,
            link=link.strip() or None,
            sort=int(sort),
            status=status if status in (0, 1) else 1,
            add_time=int(time.time()),
        )
        session.add(focus)
        session.commit()
        session.refresh(focus)
        return focus, None

    @staticmethod
    def update_focus(
        session: Session,
        focus: Focus,
        title: str,
        focus_type: int,
        focus_img: str,
        link: str,
        sort: int,
        status: int,
    ) -> tuple[Focus, str | None]:
        """编辑轮播图。"""
        if not title or not title.strip():
            return focus, "请输入轮播图标题"
        title = title.strip()
        if len(title) > 255:
            return focus, "标题长度不能超过 255 字"
        if focus_type not in FOCUS_TYPES:
            return focus, "请选择正确的轮播类型"
        if err := FocusService.validate_link(link):
            return focus, err
        if sort is None or sort < 0:
            return focus, "排序必须为不小于 0 的整数"

        focus.title = title
        focus.focus_type = focus_type
        focus.focus_img = focus_img.strip() or None
        focus.link = link.strip() or None
        focus.sort = int(sort)
        focus.status = status if status in (0, 1) else focus.status
        session.add(focus)
        session.commit()
        session.refresh(focus)
        return focus, None

    @staticmethod
    def delete_focus(session: Session, focus: Focus) -> None:
        """删除轮播图（无子表引用，直接硬删除）。"""
        session.delete(focus)
        session.commit()
