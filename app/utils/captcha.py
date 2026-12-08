"""图片验证码工具（Pillow 生成，内存缓存存储）。

存储结构：{captcha_id: {"code": str, "expire_at": float, "used": bool}}
- 一次性使用（校验成功后标记 used）
- 5 分钟过期（在读取时惰性清理）
- 不区分大小写
"""
import os
import random
import time
import uuid

from io import BytesIO

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from app.core.config import settings

# 去除易混淆字符：0/O、1/I/L、5/S
_CAPTCHA_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

CAPTCHA_CACHE: dict[str, dict] = {}

# 测试钩子：设置环境变量 RBAC_FIXED_CAPTCHA 后验证码固定为该值（便于自动化冒烟测试）
_FIXED_CAPTCHA = os.environ.get("RBAC_FIXED_CAPTCHA", "")


def _random_code(length: int = 4) -> str:
    if _FIXED_CAPTCHA:
        return _FIXED_CAPTCHA
    return "".join(random.choices(_CAPTCHA_CHARS, k=length))


def _load_font(size: int):
    """尝试加载系统字体，失败则使用默认字体。"""
    candidates = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def _generate_image(code: str) -> bytes:
    """生成带干扰的验证码 PNG 图片。"""
    width, height = 120, 40
    image = Image.new("RGB", (width, height), (245, 247, 250))
    draw = ImageDraw.Draw(image)
    font = _load_font(28)

    # 绘制 4 个字符，带随机旋转与偏移
    for i, ch in enumerate(code):
        color = random.choice(
            [(64, 158, 255), (230, 162, 60), (103, 194, 58), (245, 108, 108)]
        )
        x = 12 + i * 26
        y = random.randint(2, 8)
        draw.text((x, y), ch, font=font, fill=color)

    # 干扰线
    for _ in range(5):
        x1, y1 = random.randint(0, width), random.randint(0, height)
        x2, y2 = random.randint(0, width), random.randint(0, height)
        draw.line((x1, y1, x2, y2), fill=random.randint(150, 220), width=1)

    # 噪点
    for _ in range(120):
        draw.point(
            (random.randint(0, width), random.randint(0, height)),
            fill=random.randint(120, 200),
        )

    image = image.filter(ImageFilter.SMOOTH)
    buf = BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def generate_captcha() -> tuple[str, bytes]:
    """生成验证码，返回 (captcha_id, png_bytes)。"""
    _clean_expired()
    captcha_id = uuid.uuid4().hex
    code = _random_code(settings.CAPTCHA_CODE_LEN)
    CAPTCHA_CACHE[captcha_id] = {
        "code": code,
        "expire_at": time.time() + settings.CAPTCHA_EXPIRE,
        "used": False,
    }
    return captcha_id, _generate_image(code)


def _clean_expired() -> None:
    """清理过期验证码（惰性）。"""
    now = time.time()
    expired = [k for k, v in CAPTCHA_CACHE.items() if v["expire_at"] < now]
    for k in expired:
        CAPTCHA_CACHE.pop(k, None)


def verify_captcha(captcha_id: str | None, code: str) -> tuple[bool, str]:
    """校验验证码。

    返回 (是否通过, 提示信息)。一次性使用 + 5 分钟过期 + 不区分大小写。
    """
    if not captcha_id or captcha_id not in CAPTCHA_CACHE:
        return False, "验证码已过期，请刷新"
    item = CAPTCHA_CACHE[captcha_id]
    if item["used"]:
        CAPTCHA_CACHE.pop(captcha_id, None)
        return False, "验证码已使用，请刷新"
    if item["expire_at"] < time.time():
        CAPTCHA_CACHE.pop(captcha_id, None)
        return False, "验证码已过期，请刷新"
    if code.strip().upper() != item["code"].upper():
        return False, "验证码错误"
    # 一次性：校验成功后立即失效
    item["used"] = True
    CAPTCHA_CACHE.pop(captcha_id, None)
    return True, ""
