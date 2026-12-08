"""分页工具。"""
import math


def paginate(total: int, page: int, page_size: int = 10) -> dict:
    """根据总数与页码计算分页参数。"""
    pages = max(1, math.ceil(total / page_size))
    page = max(1, min(int(page or 1), pages))
    offset = (page - 1) * page_size
    return {
        "total": total,
        "page": page,
        "pages": pages,
        "page_size": page_size,
        "offset": offset,
    }


def format_time(ts: int | None) -> str:
    """Unix 时间戳 → Y-m-d H:i:s。"""
    import time as _time

    if not ts:
        return "-"
    return _time.strftime("%Y-%m-%d %H:%M:%S", _time.localtime(ts))
