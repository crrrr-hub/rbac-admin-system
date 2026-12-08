"""角色管理路由（FR-004）：列表/增删改/树形授权。"""
from fastapi import APIRouter, Depends, Form, Request
from sqlmodel import Session

from app.core.db import get_session
from app.core.deps import render, redirect
from app.core.security import log_action
from app.models.role import Role
from app.services.role_service import RoleService

router = APIRouter()


@router.get("/role")
def role_list(
    request: Request,
    page: int = 1,
    keyword: str = "",
    msg: str = "",
    session: Session = Depends(get_session),
):
    """角色列表（分页 + 名称搜索）。"""
    data = RoleService.list_roles(session, page, keyword)
    data["msg"] = msg
    return render(request, "role/list.html", data)


@router.get("/role/add")
def role_add(request: Request):
    """增加角色表单页。"""
    return render(request, "role/form.html", {"is_edit": False, "form": {}, "error": ""})


@router.post("/role/doAdd")
def role_do_add(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行增加角色。"""
    role, err = RoleService.create_role(session, title, description, status)
    if err:
        return render(
            request,
            "role/form.html",
            {
                "is_edit": False,
                "form": {"title": title, "description": description, "status": status},
                "error": err,
            },
        )
    log_action("增加角色", request.session.get("username"), f"id={role.id} title={role.title}")
    return redirect("/role", "角色添加成功")


@router.get("/role/edit")
def role_edit(request: Request, id: int, session: Session = Depends(get_session)):
    """编辑角色表单页。"""
    role = session.get(Role, id)
    if not role:
        return render(request, "error/404.html", {}, status_code=404)
    return render(
        request,
        "role/form.html",
        {
            "is_edit": True,
            "form": {
                "title": role.title,
                "description": role.description or "",
                "status": role.status,
            },
            "error": "",
        },
    )


@router.post("/role/doEdit")
def role_do_edit(
    request: Request,
    id: int = Form(...),
    title: str = Form(...),
    description: str = Form(""),
    status: int = Form(1),
    session: Session = Depends(get_session),
):
    """执行修改角色。"""
    role = session.get(Role, id)
    if not role:
        return render(request, "error/404.html", {}, status_code=404)
    updated, err = RoleService.update_role(session, role, title, description, status)
    if err:
        return render(
            request,
            "role/form.html",
            {
                "is_edit": True,
                "form": {"title": title, "description": description, "status": status},
                "error": err,
            },
        )
    log_action("编辑角色", request.session.get("username"), f"id={updated.id} title={updated.title}")
    return redirect("/role", "角色修改成功")


@router.get("/role/delete")
def role_delete(request: Request, id: int, session: Session = Depends(get_session)):
    """删除角色（AC-031/AC-032）。"""
    role = session.get(Role, id)
    if not role:
        return render(request, "error/404.html", {}, status_code=404)
    ok, err = RoleService.delete_role(session, role)
    if not ok:
        return redirect("/role", err)
    log_action("删除角色", request.session.get("username"), f"id={id} title={role.title}")
    return redirect("/role", "角色删除成功")


@router.get("/role/auth")
def role_auth(request: Request, id: int, session: Session = Depends(get_session)):
    """角色授权页（权限树，AC-028/AC-030）。"""
    role = session.get(Role, id)
    if not role:
        return render(request, "error/404.html", {}, status_code=404)
    tree, checked = RoleService.build_permission_tree(session, id)
    return render(
        request,
        "role/auth.html",
        {
            "role": role,
            "tree": tree,
            "checked_count": len(checked),
        },
    )


@router.post("/role/doAuth")
def role_do_auth(
    request: Request,
    id: int = Form(...),
    access_ids: list[int] = Form(default=[]),
    session: Session = Depends(get_session),
):
    """执行角色授权：事务内先删后插（AC-029）。"""
    role = session.get(Role, id)
    if not role:
        return render(request, "error/404.html", {}, status_code=404)
    RoleService.save_auth(session, id, access_ids)
    log_action(
        "角色授权",
        request.session.get("username"),
        f"role_id={id} title={role.title} count={len(access_ids)}",
    )
    return redirect("/role", "授权保存成功，受影响用户下次登录生效")
