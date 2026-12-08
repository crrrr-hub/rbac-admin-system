"""数据库引擎与会话管理（SQLModel + pymysql）。"""
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, echo=False)


def get_session():
    """FastAPI 依赖：为每个请求提供独立的数据库会话。"""
    with Session(engine) as session:
        yield session


def create_tables() -> None:
    """根据 SQLModel 模型创建表（不覆盖 rbac.sql 初始化场景，仅作兜底）。"""
    # 导入模型以确保注册到元数据
    import app.models  # noqa: F401

    SQLModel.metadata.create_all(engine)
