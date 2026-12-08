"""角色表模型，对应 rbac.sql 的 role 表。"""
from typing import Optional

from sqlmodel import Field, SQLModel


class Role(SQLModel, table=True):
    __tablename__ = "role"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=255)
    description: Optional[str] = Field(default=None, max_length=255)
    status: int = Field(default=1)  # 1 启用 / 0 禁用
    add_time: int = Field(default=0)
