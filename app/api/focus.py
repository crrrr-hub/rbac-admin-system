"""轮播图管理路由（FR-006）：列表/增删改/图片上传。"""
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from sqlmodel import Session

from app.core.config import settings
from app.core.db import get_session
from app.core.deps import render, redirect
from app.core.security import log_action
from app.models.focus import Focus
from app.services.focus_service import FOCUS_TYPES, FocusService

router = APIRouter()

# 允许上传的图片类型与大小上限
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_UPLOAD_BYTES = 2 * 1024 * 1024  # 2MB


@router.get("/focus")
def focus_list(
    request: Request,
    page: int = 1,
    keyword: str = "",
    msg: str = "",
    session: Session = Depends(get_session),
):
    """轮播图列表（分页 + 标题搜索）。"""
    data = FocusService.list_focus(session, page, keyword)
    data["msg"] = msg
    return render(request, "focus/list.html", data)


@router.get("/focus/add")
def focus_add(request: Request):
    """增加轮播图表单页。"""
    return render(
        request,
        "focus/form.html",
        {
            "is_edit": False,
            "form": {"focus_type": 1, "sort": 100, "status": 1},
            "focus_types": FOCUS_TYPES,
            "error": "",
            "edit_id": None,
        },
    )


@router.post("/focus/doAdd")
def focus_do_add(
    request: Request,
    title: str = Form(""),
    focus_type: int = Form(1),
    focus_img: str = Form(""),
    link: str = Form(""),
    sort: int = Form(100),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行增加轮播图。"""
    focus, err = FocusService.create_focus(session, title, focus_type, focus_img, link, sort, status)
    if err:
        return render(
            request,
            "focus/form.html",
            {
                "is_edit": False,
                "form": {
                    "title": title,
                    "focus_type": focus_type,
                    "focus_img": focus_img,
                    "link": link,
                    "sort": sort,
                    "status": status,
                },
                "focus_types": FOCUS_TYPES,
                "error": err,
                "edit_id": None,
            },
        )
    log_action("增加轮播图", request.session.get("username"), f"id={focus.id} title={focus.title}")
    return redirect("/focus", "轮播图添加成功")


@router.get("/focus/edit")
def focus_edit(request: Request, id: int, session: Session = Depends(get_session)):
    """编辑轮播图表单页（预填数据）。"""
    focus = session.get(Focus, id)
    if not focus:
        return render(request, "error/404.html", {}, status_code=404)
    return render(
        request,
        "focus/form.html",
        {
            "is_edit": True,
            "edit_id": focus.id,
            "form": {
                "title": focus.title or "",
                "focus_type": focus.focus_type or 1,
                "focus_img": focus.focus_img or "",
                "link": focus.link or "",
                "sort": focus.sort if focus.sort is not None else 100,
                "status": focus.status,
            },
            "focus_types": FOCUS_TYPES,
            "error": "",
        },
    )


@router.post("/focus/doEdit")
def focus_do_edit(
    request: Request,
    id: int = Form(...),
    title: str = Form(""),
    focus_type: int = Form(1),
    focus_img: str = Form(""),
    link: str = Form(""),
    sort: int = Form(100),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行修改轮播图。"""
    focus = session.get(Focus, id)
    if not focus:
        return render(request, "error/404.html", {}, status_code=404)
    updated, err = FocusService.update_focus(session, focus, title, focus_type, focus_img, link, sort, status)
    if err:
        return render(
            request,
            "focus/form.html",
            {
                "is_edit": True,
                "edit_id": focus.id,
                "form": {
                    "title": title,
                    "focus_type": focus_type,
                    "focus_img": focus_img,
                    "link": link,
                    "sort": sort,
                    "status": status,
                },
                "focus_types": FOCUS_TYPES,
                "error": err,
            },
        )
    log_action("编辑轮播图", request.session.get("username"), f"id={updated.id} title={updated.title}")
    return redirect("/focus", "轮播图修改成功")


@router.get("/focus/delete")
def focus_delete(request: Request, id: int, session: Session = Depends(get_session)):
    """删除轮播图。"""
    focus = session.get(Focus, id)
    if not focus:
        return render(request, "error/404.html", {}, status_code=404)
    FocusService.delete_focus(session, focus)
    log_action("删除轮播图", request.session.get("username"), f"id={id} title={focus.title}")
    return redirect("/focus", "轮播图删除成功")


@router.post("/focus/upload")
async def focus_upload(file: UploadFile = File(...)):
    """轮播图图片上传（Ajax），返回图片访问路径。

    返回 JSON：{"code": 0, "url": "/static/upload/focus/..."} 或 {"code": 1, "msg": "..."}
    """
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXT:
        return {"code": 1, "msg": "仅支持 jpg/jpeg/png/gif/webp 图片"}
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        return {"code": 1, "msg": "图片大小不能超过 2MB"}
    if not content:
        return {"code": 1, "msg": "上传文件为空"}

    day = datetime.now().strftime("%Y%m%d")
    target_dir = settings.UPLOAD_DIR / "focus" / day
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    target = target_dir / filename
    with target.open("wb") as f:
        f.write(content)

    url = f"/static/upload/focus/{day}/{filename}"
    return {"code": 0, "url": url}
