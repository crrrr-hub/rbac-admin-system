"""角色-权限关联表模型，对应 rbac.sql 的 role_access 表。"""
from typing import Optional

from sqlmodel import Field, SQLModel


class RoleAccess(SQLModel, table=True):
    __tablename__ = "role_access"

    # rbac.sql 原表无主键，这里补充自增主键便于 ORM 操作（不影响原表字段语义）
    id: Optional[int] = Field(default=None, primary_key=True)
    role_id: int = Field(index=True)
    access_id: int = Field(index=True)
