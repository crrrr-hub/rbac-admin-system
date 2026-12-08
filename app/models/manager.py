"""管理员（用户）表模型，对应 rbac.sql 的 manager 表。"""
from typing import Optional

from sqlmodel import Field, SQLModel


class Manager(SQLModel, table=True):
    __tablename__ = "manager"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=255)
    password: str = Field(max_length=255)  # bcrypt(60+) 或 MD5(32) 兼容
    mobile: Optional[str] = Field(default=None, max_length=11)
    email: Optional[str] = Field(default=None, max_length=255)
    status: int = Field(default=1)  # 1 启用 / 0 禁用
    role_id: Optional[int] = Field(default=None, index=True)
    add_time: int = Field(default=0)  # Unix 时间戳
    is_super: int = Field(default=0)  # 1=超级管理员（免权限校验）
