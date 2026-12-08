"""安全模块：密码工具再导出 + 日志记录。

密码哈希/校验逻辑见 app/utils/crypto.py（bcrypt + MD5 兼容）。
"""
import logging
from datetime import datetime

from app.core.config import settings
from app.utils.crypto import hash_password, md5, verify_password  # noqa: F401

# ---------- 日志（logs/app.log） ----------
settings.LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("rbac")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.FileHandler(settings.LOG_FILE, encoding="utf-8")
    _handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S")
    )
    logger.addHandler(_handler)


def log_action(action: str, operator: str, detail: str = "") -> None:
    """记录关键操作日志（登录成功/失败、授权变更、删除操作）。"""
    logger.info("%s | 操作人=%s | %s", action, operator or "-", detail)


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
