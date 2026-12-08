"""权限管理路由（FR-005）：树形表格/增删改。"""
from fastapi import APIRouter, Depends, Form, Request
from sqlmodel import Session

from app.core.db import get_session
from app.core.deps import render, redirect
from app.core.security import log_action
from app.models.access import Access
from app.services.access_service import AccessService

router = APIRouter()


@router.get("/access")
def access_list(request: Request, msg: str = "", session: Session = Depends(get_session)):
    """权限列表（树形表格，AC-034）。"""
    tree = AccessService.build_tree(session)
    return render(request, "access/list.html", {"tree": tree, "msg": msg})


@router.get("/access/add")
def access_add(request: Request, module_id: int = 0, session: Session = Depends(get_session)):
    """增加权限表单页。"""
    return render(
        request,
        "access/form.html",
        {
            "is_edit": False,
            "form": {"type": 1, "module_id": module_id, "sort": 100, "status": 1},
            "modules": AccessService.build_tree(session),
            "error": "",
        },
    )


@router.post("/access/doAdd")
def access_do_add(
    request: Request,
    type: int = Form(...),
    module_id: int = Form(0),
    module_name: str = Form(""),
    action_name: str = Form(""),
    url: str = Form(""),
    sort: int = Form(100),
    description: str = Form(""),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行增加权限。"""
    access, err = AccessService.create_access(
        session, type, module_id, module_name, action_name, url, sort, description, status
    )
    if err:
        return render(
            request,
            "access/form.html",
            {
                "is_edit": False,
                "form": {
                    "type": type,
                    "module_id": module_id,
                    "module_name": module_name,
                    "action_name": action_name,
                    "url": url,
                    "sort": sort,
                    "description": description,
                    "status": status,
                },
                "modules": AccessService.build_tree(session),
                "error": err,
            },
        )
    log_action("增加权限", request.session.get("username"), f"id={access.id}")
    return redirect("/access", "权限添加成功")


@router.get("/access/edit")
def access_edit(request: Request, id: int, session: Session = Depends(get_session)):
    """编辑权限表单页。"""
    access = session.get(Access, id)
    if not access:
        return render(request, "error/404.html", {}, status_code=404)
    return render(
        request,
        "access/form.html",
        {
            "is_edit": True,
            "form": {
                "type": access.type,
                "module_id": access.module_id,
                "module_name": access.module_name or "",
                "action_name": access.action_name or "",
                "url": access.url or "",
                "sort": access.sort,
                "description": access.description or "",
                "status": access.status,
            },
            "modules": AccessService.build_tree(session),
            # URL 修改影响提示：列出已授权该权限的角色（AC-039）
            "affected_roles": AccessService.affected_roles(session, access.id),
            "error": "",
        },
    )


@router.post("/access/doEdit")
def access_do_edit(
    request: Request,
    id: int = Form(...),
    type: int = Form(...),
    module_id: int = Form(0),
    module_name: str = Form(""),
    action_name: str = Form(""),
    url: str = Form(""),
    sort: int = Form(100),
    description: str = Form(""),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行修改权限。"""
    access = session.get(Access, id)
    if not access:
        return render(request, "error/404.html", {}, status_code=404)
    updated, err = AccessService.update_access(
        session, access, type, module_id, module_name, action_name, url, sort, description, status
    )
    if err:
        return render(
            request,
            "access/form.html",
            {
                "is_edit": True,
                "form": {
                    "type": type,
                    "module_id": module_id,
                    "module_name": module_name,
                    "action_name": action_name,
                    "url": url,
                    "sort": sort,
                    "description": description,
                    "status": status,
                },
                "modules": AccessService.build_tree(session),
                "error": err,
            },
        )
    log_action("编辑权限", request.session.get("username"), f"id={updated.id}")
    return redirect("/access", "权限修改成功")


@router.get("/access/delete")
def access_delete(request: Request, id: int, session: Session = Depends(get_session)):
    """删除权限（AC-040/AC-041）。"""
    access = session.get(Access, id)
    if not access:
        return render(request, "error/404.html", {}, status_code=404)
    ok, err = AccessService.delete_access(session, access)
    if not ok:
        return redirect("/access", err)
    log_action("删除权限", request.session.get("username"), f"id={id}")
    return redirect("/access", "权限删除成功")
