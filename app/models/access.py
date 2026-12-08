"""权限表模型，对应 rbac.sql 的 access 表。

type: 1=模块  2=菜单/页面  3=操作/接口
"""
from typing import Optional

from sqlmodel import Field, SQLModel


class Access(SQLModel, table=True):
    __tablename__ = "access"

    id: Optional[int] = Field(default=None, primary_key=True)
    module_name: str = Field(default="0", max_length=255)  # type=1 使用
    type: int = Field(default=2)
    action_name: Optional[str] = Field(default=None, max_length=255)  # type=2/3 使用
    url: Optional[str] = Field(default=None, max_length=255)
    module_id: int = Field(default=0, index=True)  # 顶级模块=0
    sort: int = Field(default=100)
    description: Optional[str] = Field(default=None, max_length=255)
    add_time: int = Field(default=0)
    status: int = Field(default=1)
