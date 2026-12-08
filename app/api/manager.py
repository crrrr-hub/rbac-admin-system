"""管理员管理路由（FR-003）。URL 权限由 AuthMiddleware 统一拦截。"""
from fastapi import APIRouter, Depends, Form, Request
from sqlmodel import Session

from app.core.db import get_session
from app.core.deps import redirect, render
from app.core.security import log_action
from app.models.manager import Manager
from app.services.manager_service import ManagerService

router = APIRouter()


@router.get("/manager")
def manager_list(
    request: Request,
    page: int = 1,
    keyword: str = "",
    msg: str = "",
    session: Session = Depends(get_session),
):
    """管理员列表（分页 + 用户名/手机号搜索）。"""
    data = ManagerService.list_managers(session, page, keyword)
    data["msg"] = msg
    return render(request, "manager/list.html", data)


@router.get("/manager/add")
def manager_add(request: Request, session: Session = Depends(get_session)):
    """增加管理员表单页。"""
    roles = ManagerService.get_enabled_roles(session)
    return render(
        request,
        "manager/form.html",
        {
            "is_edit": False,
            "form": {},
            "roles": roles,
            "error": "",
            "edit_id": None,
        },
    )


@router.post("/manager/doAdd")
def manager_do_add(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    mobile: str = Form(""),
    email: str = Form(""),
    role_id: int = Form(0),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行增加管理员。"""
    manager, err = ManagerService.create_manager(
        session, username, password, mobile, email, role_id, status
    )
    if err:
        roles = ManagerService.get_enabled_roles(session)
        return render(
            request,
            "manager/form.html",
            {
                "is_edit": False,
                "form": {
                    "username": username,
                    "mobile": mobile,
                    "email": email,
                    "role_id": role_id,
                    "status": status,
                },
                "roles": roles,
                "error": err,
                "edit_id": None,
            },
        )
    log_action("增加管理员", request.session.get("username"), f"id={manager.id} username={manager.username}")
    return redirect("/manager", "管理员添加成功")


@router.get("/manager/edit")
def manager_edit(
    request: Request,
    id: int,
    session: Session = Depends(get_session),
):
    """编辑管理员表单页（预填数据）。"""
    manager = session.get(Manager, id)
    if not manager:
        return render(request, "error/404.html", {}, status_code=404)
    roles = ManagerService.get_enabled_roles(session)
    return render(
        request,
        "manager/form.html",
        {
            "is_edit": True,
            "edit_id": manager.id,
            "form": {
                "username": manager.username,
                "mobile": manager.mobile or "",
                "email": manager.email or "",
                "role_id": manager.role_id or 0,
                "status": manager.status,
            },
            "roles": roles,
            "error": "",
        },
    )


@router.post("/manager/doEdit")
def manager_do_edit(
    request: Request,
    id: int = Form(...),
    mobile: str = Form(""),
    email: str = Form(""),
    role_id: int = Form(0),
    status: int = Form(1),
    password: str = Form(""),
    session: Session = Depends(get_session),
):
    """执行修改管理员（密码留空不修改，AC-019）。"""
    manager = session.get(Manager, id)
    if not manager:
        return render(request, "error/404.html", {}, status_code=404)

    # 禁止修改/禁用超级管理员 admin（id=1）等账号的核心字段安全限制
    if manager.is_super == 1 and status == 0:
        return render(
            request,
            "manager/form.html",
            {
                "is_edit": True,
                "edit_id": manager.id,
                "form": {
                    "username": manager.username,
                    "mobile": manager.mobile or "",
                    "email": manager.email or "",
                    "role_id": manager.role_id or 0,
                    "status": manager.status,
                },
                "roles": ManagerService.get_enabled_roles(session),
                "error": "超级管理员账号不可被禁用",
            },
        )

    updated, err = ManagerService.update_manager(
        session, manager, mobile, email, role_id, status, password
    )
    if err:
        roles = ManagerService.get_enabled_roles(session)
        return render(
            request,
            "manager/form.html",
            {
                "is_edit": True,
                "edit_id": manager.id,
                "form": {
                    "username": manager.username,
                    "mobile": mobile,
                    "email": email,
                    "role_id": role_id,
                    "status": status,
                },
                "roles": roles,
                "error": err,
            },
        )
    log_action("编辑管理员", request.session.get("username"), f"id={updated.id} username={updated.username}")
    return redirect("/manager", "管理员修改成功")


@router.get("/manager/delete")
def manager_delete(
    request: Request,
    id: int,
    session: Session = Depends(get_session),
):
    """删除管理员（AC-021/AC-022）。"""
    manager = session.get(Manager, id)
    if not manager:
        return render(request, "error/404.html", {}, status_code=404)
    # 禁止删除当前登录账号（AC-022）
    if manager.id == request.session.get("user_id"):
        return redirect("/manager", "不能操作当前登录账号")
    if manager.is_super == 1:
        return redirect("/manager", "超级管理员账号不可删除")
    ManagerService.delete_manager(session, manager)
    log_action("删除管理员", request.session.get("username"), f"id={id} username={manager.username}")
    return redirect("/manager", "管理员删除成功")
