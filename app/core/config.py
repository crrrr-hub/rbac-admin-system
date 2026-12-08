"""核心配置：数据库连接、会话、验证码等常量集中管理。"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # 项目根目录


class Settings:
    # ---------- 数据库连接（需求指定配置） ----------
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = "123456"
    DB_NAME = "hongxinrbac"

    @property
    def DATABASE_URL(self) -> str:
        # SQLModel 使用 pymysql 驱动，统一 utf8mb4 字符集
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        )

    # ---------- 会话 ----------
    # 生产环境务必修改为随机长字符串
    SECRET_KEY = "rbac-hongxin-secret-key-2026-please-change-in-production"
    SESSION_MAX_AGE = 7200  # 登录态有效期：2 小时

    # ---------- 验证码 ----------
    CAPTCHA_EXPIRE = 300       # 验证码有效期 5 分钟
    CAPTCHA_CODE_LEN = 4       # 验证码长度

    # ---------- 登录防爆破 ----------
    LOGIN_MAX_FAIL = 5         # 连续失败次数
    LOGIN_LOCK_SECONDS = 60    # 锁定秒数

    # ---------- 分页 ----------
    PAGE_SIZE = 10

    # ---------- 日志 ----------
    LOG_DIR = BASE_DIR / "logs"
    LOG_FILE = LOG_DIR / "app.log"

    # ---------- 静态资源 ----------
    STATIC_DIR = BASE_DIR / "app" / "static"
    UPLOAD_DIR = STATIC_DIR / "upload"
    TEMPLATE_DIR = BASE_DIR / "app" / "templates"

    # ---------- 菜单模块图标映射（按 access.module_name 区分） ----------
    MODULE_ICONS = {
        "管理员管理": "user",
        "角色管理": "role",
        "权限管理": "lock",
        "轮播图管理": "image",
    }
    DEFAULT_MODULE_ICON = "dashboard"


settings = Settings()
