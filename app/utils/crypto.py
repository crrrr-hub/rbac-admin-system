"""密码工具：bcrypt 与 MD5 兼容两段式。

策略（见 SDD 4.6）：
- rbac.sql 预置账号密码为 MD5 哈希（如 MD5("123456") = e10adc...）
- 新密码使用 bcrypt（以 $2 开头）
- 登录校验：先按 bcrypt 校验，失败再按 MD5 兜底比对
"""
import hashlib

try:
    import bcrypt

    HAS_BCRYPT = True
except ImportError:  # 环境无 bcrypt 时降级为 MD5，保证可运行
    HAS_BCRYPT = False


def md5(plain: str) -> str:
    """MD5 摘要（兼容初始数据）。"""
    return hashlib.md5(plain.encode("utf-8")).hexdigest()


def hash_password(plain: str) -> str:
    """生成密码哈希：优先 bcrypt，降级为 MD5。"""
    if not plain:
        raise ValueError("密码不能为空")
    if HAS_BCRYPT:
        return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    return md5(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """校验密码：bcrypt 优先，MD5 兜底。"""
    if not plain or not hashed:
        return False
    if hashed.startswith("$2"):  # bcrypt 哈希
        if not HAS_BCRYPT:
            return False
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
        except (ValueError, TypeError):
            return False
    # 兼容初始 MD5 数据（大小写不敏感）
    return md5(plain) == hashed.lower()
