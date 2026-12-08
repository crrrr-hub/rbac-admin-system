"""轮播图表模型（P2 扩展，本期仅占位页与统计使用），对应 rbac.sql 的 focus 表。"""
from typing import Optional

from sqlmodel import Field, SQLModel


class Focus(SQLModel, table=True):
    __tablename__ = "focus"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: Optional[str] = Field(default=None, max_length=255)
    focus_type: Optional[int] = Field(default=None)
    focus_img: Optional[str] = Field(default=None, max_length=255)
    link: Optional[str] = Field(default=None, max_length=255)
    sort: Optional[int] = Field(default=None)
    status: Optional[int] = Field(default=None)
    add_time: Optional[int] = Field(default=None)
