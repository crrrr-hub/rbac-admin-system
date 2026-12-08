"""一键初始化数据库：创建数据库并执行 db/init.sql。

用法：
    python scripts/init_db.py
    python scripts/init_db.py --host 127.0.0.1 --port 3306 --user root --password 123456
"""
import argparse
import sys
from pathlib import Path

try:
    import pymysql
except ImportError:
    print("缺少依赖 pymysql，请先执行：pip install -r requirements.txt")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent.parent
SQL_FILE = BASE_DIR / "db" / "init.sql"


def main() -> None:
    parser = argparse.ArgumentParser(description="初始化 hongxinrbac 数据库")
    parser.add_argument("--host", default="127.0.0.1", help="MySQL 主机")
    parser.add_argument("--port", type=int, default=3306, help="MySQL 端口")
    parser.add_argument("--user", default="root", help="MySQL 用户")
    parser.add_argument("--password", default="123456", help="MySQL 密码")
    args = parser.parse_args()

    if not SQL_FILE.exists():
        print(f"未找到初始化脚本：{SQL_FILE}")
        sys.exit(1)

    sql = SQL_FILE.read_text(encoding="utf-8")
    try:
        # 不指定 database，先连上服务器（脚本内会自动建库）
        conn = pymysql.connect(
            host=args.host,
            port=args.port,
            user=args.user,
            password=args.password,
            charset="utf8mb4",
            autocommit=True,
        )
        cursor = conn.cursor()
        for statement in sql.split(";"):
            stmt = statement.strip()
            if not stmt:
                continue
            try:
                cursor.execute(stmt)
            except pymysql.err.ProgrammingError as e:
                # 跳过已存在的数据库等可忽略错误
                if "already exists" not in str(e).lower():
                    raise
        cursor.close()
        conn.close()
        print("数据库初始化成功：hongxinrbac")
        print("预置账号：admin / 123456（超级管理员）")
        print("         zhangsan / 123456（软件部门）")
        print("         lisi / 123456（销售部门）")
    except pymysql.err.OperationalError as e:
        print(f"数据库连接失败：{e}")
        print("请确认 MySQL 服务已启动，且账号密码正确（可在 scripts/init_db.py 或 app/core/config.py 中修改）。")
        sys.exit(1)


if __name__ == "__main__":
    main()
