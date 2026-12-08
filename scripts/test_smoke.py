"""RBAC 系统端到端冒烟测试（按功能模块分组）。

用法：
    python scripts/test_smoke.py role        # 功能1：角色管理
    python scripts/test_smoke.py manager     # 功能2：用户管理
    python scripts/test_smoke.py access      # 功能3：权限管理
    python scripts/test_smoke.py auth        # 功能4：角色授权
    python scripts/test_smoke.py permission  # 功能5：权限校验
    python scripts/test_smoke.py menu        # 功能6：动态菜单
    python scripts/test_smoke.py focus       # 功能6.5：轮播图 CRUD
    python scripts/test_smoke.py authflow    # 功能7：授权生效全流程
    python scripts/test_smoke.py all         # 全部顺序执行

前置条件：服务已启动且设置了环境变量 RBAC_FIXED_CAPTCHA=TEST
"""
import sys
from urllib.parse import unquote

import pymysql
import requests

BASE = "http://127.0.0.1:8000"
CAPTCHA = "TEST"
DB = dict(host="127.0.0.1", user="root", password="123456", database="hongxinrbac", charset="utf8mb4", autocommit=True)

PASS, FAIL = [], []


def check(name: str, cond: bool, detail: str = ""):
    tag = "PASS" if cond else "FAIL"
    print(f"  [{tag}] {name}" + (f"  -- {detail}" if detail and not cond else ""))
    (PASS if cond else FAIL).append(name)


def db():
    return pymysql.connect(**DB)


def get_captcha(s: requests.Session):
    r = s.get(f"{BASE}/captcha")
    assert r.status_code == 200 and r.headers.get("content-type", "").startswith("image/png")


def login(s: requests.Session, username: str, password: str) -> requests.Response:
    get_captcha(s)
    return s.post(
        f"{BASE}/login",
        data={"username": username, "password": password, "captcha": CAPTCHA},
        allow_redirects=False,
    )


def new_session():
    return requests.Session()


def loc_is(r: requests.Response, path: str) -> bool:
    """重定向断言：/role?msg=xxx 视为命中 /role。"""
    loc = r.headers.get("location", "")
    return loc.split("?")[0] == path


def loc_msg(r: requests.Response) -> str:
    """解码头部的 flash 消息。"""
    loc = r.headers.get("location", "")
    if "msg=" in loc:
        return unquote(loc.split("msg=", 1)[1])
    return ""


# ============================================================ 功能1：角色管理
def test_role():
    print("== 功能1：角色管理（增删改查） ==")
    s = new_session()
    r = login(s, "admin", "123456")
    check("admin 登录成功（302 → /）", r.status_code == 302 and r.headers.get("location") == "/", f"status={r.status_code}")

    # 列表
    r = s.get(f"{BASE}/role")
    check("GET /role 返回 200", r.status_code == 200)
    check("列表包含预置角色", "超级管理员" in r.text and "软件部门" in r.text and "销售部门" in r.text)

    # 增加
    r = s.get(f"{BASE}/role/add")
    check("GET /role/add 表单页 200", r.status_code == 200)
    r = s.post(
        f"{BASE}/role/doAdd",
        data={"title": "测试角色A", "description": "自动化测试角色", "status": 1},
        allow_redirects=False,
    )
    check("POST /role/doAdd 新增成功（302 → /role）", r.status_code == 302 and loc_is(r, "/role"))
    r = s.get(f"{BASE}/role?keyword=测试角色A")
    check("列表出现新角色「测试角色A」", "测试角色A" in r.text)

    # 唯一性校验
    r = s.post(
        f"{BASE}/role/doAdd",
        data={"title": "测试角色A", "description": "", "status": 1},
    )
    check("重复角色名提示「角色名称已存在」", "角色名称已存在" in r.text)

    # 取新角色 id
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, status FROM role WHERE title=%s", ("测试角色A",))
    row = cur.fetchone()
    check("数据库 role 表新增记录", row is not None and row[2] == 1)
    role_id = row[0] if row else None

    # 编辑
    r = s.get(f"{BASE}/role/edit?id={role_id}")
    check("GET /role/edit 表单页 200", r.status_code == 200 and "测试角色A" in r.text)
    r = s.post(
        f"{BASE}/role/doEdit",
        data={"id": role_id, "title": "测试角色A改", "description": "已修改", "status": 1},
        allow_redirects=False,
    )
    check("POST /role/doEdit 修改成功（302 → /role）", r.status_code == 302 and loc_is(r, "/role"))
    cur.execute("SELECT title FROM role WHERE id=%s", (role_id,))
    check("数据库角色名已更新", cur.fetchone()[0] == "测试角色A改")

    # 删除（未引用角色可删）
    r = s.get(f"{BASE}/role/delete?id={role_id}", allow_redirects=False)
    check("删除未引用角色（302 → /role）", r.status_code == 302 and loc_is(r, "/role"))
    cur.execute("SELECT COUNT(*) FROM role WHERE id=%s", (role_id,))
    check("数据库角色已删除", cur.fetchone()[0] == 0)

    # 删除被引用角色应被拒绝（zhangsan 属于角色 14）
    r = s.get(f"{BASE}/role/delete?id=14", allow_redirects=False)
    check("删除被引用角色被拒绝并提示「存在用户」",
          r.status_code == 302 and "存在" in loc_msg(r), loc_msg(r))
    conn.close()


# ============================================================ 功能2：用户管理
def test_manager():
    print("== 功能2：用户管理（增删改查 + 选择角色） ==")
    s = new_session()
    login(s, "admin", "123456")

    r = s.get(f"{BASE}/manager")
    check("GET /manager 返回 200", r.status_code == 200)
    check("列表包含预置用户", "admin" in r.text and "zhangsan" in r.text)

    r = s.get(f"{BASE}/manager/add")
    check("GET /manager/add 表单页 200", r.status_code == 200)
    check("表单包含角色下拉（软件部门/销售部门）", "软件部门" in r.text and "销售部门" in r.text)

    # 新增
    r = s.post(
        f"{BASE}/manager/doAdd",
        data={"username": "test01", "password": "123456", "mobile": "13800138000",
              "email": "test01@test.com", "role_id": "14", "status": "1"},
        allow_redirects=False,
    )
    check("POST /manager/doAdd 新增成功（302 → /manager）", r.status_code == 302 and loc_is(r, "/manager"))

    # 重复用户名
    r = s.post(
        f"{BASE}/manager/doAdd",
        data={"username": "test01", "password": "123456", "mobile": "13800138001",
              "email": "", "role_id": "14", "status": "1"},
    )
    check("重复用户名提示「用户名已存在」", "用户名已存在" in r.text)

    # 手机号格式
    r = s.post(
        f"{BASE}/manager/doAdd",
        data={"username": "test02", "password": "123456", "mobile": "12345",
              "email": "", "role_id": "14", "status": "1"},
    )
    check("手机号不足 11 位提示「手机号格式不正确」", "手机号格式不正确" in r.text)

    # 未选择角色
    r = s.post(
        f"{BASE}/manager/doAdd",
        data={"username": "test03", "password": "123456", "mobile": "13800138003",
              "email": "", "role_id": "0", "status": "1"},
    )
    check("未选角色提示「请选择角色」", "请选择角色" in r.text)

    # 数据库断言
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT id, username, role_id, status FROM manager WHERE username=%s", ("test01",))
    row = cur.fetchone()
    check("数据库 manager 表新增 test01", row is not None and row[2] == 14 and row[3] == 1)
    uid = row[0] if row else None

    # 编辑：修改手机号 + 改角色为销售部门(16)，密码留空
    r = s.get(f"{BASE}/manager/edit?id={uid}")
    check("GET /manager/edit 表单页 200", r.status_code == 200 and "test01" in r.text)
    cur.execute("SELECT password FROM manager WHERE id=%s", (uid,))
    pwd_before = cur.fetchone()[0]
    r = s.post(
        f"{BASE}/manager/doEdit",
        data={"id": uid, "mobile": "13900139000", "email": "new@test.com",
              "role_id": "16", "status": "1", "password": ""},
        allow_redirects=False,
    )
    check("POST /manager/doEdit 修改成功（302 → /manager）", r.status_code == 302 and loc_is(r, "/manager"))
    cur.execute("SELECT mobile, role_id, password FROM manager WHERE id=%s", (uid,))
    m, rid, pwd = cur.fetchone()
    check("手机号/角色已更新", m == "13900139000" and rid == 16)
    check("密码留空未修改", pwd == pwd_before)

    # 搜索
    r = s.get(f"{BASE}/manager?keyword=test01")
    check("搜索 keyword=test01 命中且不含其他用户", "test01" in r.text and "zhangsan" not in r.text)

    # 删除保护：删除当前登录账号
    r = s.get(f"{BASE}/manager/delete?id=1", allow_redirects=False)
    check("删除当前登录账号被拒绝并提示", r.status_code == 302 and "不能操作当前登录账号" in loc_msg(r), loc_msg(r))
    # 删除 test01
    r = s.get(f"{BASE}/manager/delete?id={uid}", allow_redirects=False)
    check("删除 test01 成功（302 → /manager）", r.status_code == 302 and loc_is(r, "/manager"))
    cur.execute("SELECT COUNT(*) FROM manager WHERE id=%s", (uid,))
    check("数据库 test01 已删除", cur.fetchone()[0] == 0)
    conn.close()


# ============================================================ 功能3：权限管理
def test_access():
    print("== 功能3：权限管理（增删改查） ==")
    s = new_session()
    login(s, "admin", "123456")

    r = s.get(f"{BASE}/access")
    check("GET /access 树形表格 200", r.status_code == 200)
    check("包含三级数据（管理员管理/管理员列表/编辑管理员）",
          "管理员管理" in r.text and "管理员列表" in r.text and "编辑管理员" in r.text)

    # 新增 type=1 模块
    r = s.get(f"{BASE}/access/add")
    check("GET /access/add 表单页 200", r.status_code == 200)
    r = s.post(
        f"{BASE}/access/doAdd",
        data={"type": "1", "module_id": "0", "module_name": "测试模块", "action_name": "",
              "url": "", "sort": "200", "description": "自动化测试", "status": "1"},
        allow_redirects=False,
    )
    check("新增 type=1 模块成功（302 → /access）", r.status_code == 302 and loc_is(r, "/access"))

    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT id FROM access WHERE module_name=%s AND type=1", ("测试模块",))
    mod_id = cur.fetchone()[0]

    # 新增 type=2 菜单（挂在测试模块下）
    r = s.post(
        f"{BASE}/access/doAdd",
        data={"type": "2", "module_id": str(mod_id), "module_name": "", "action_name": "测试列表",
              "url": "test/list", "sort": "10", "description": "", "status": "1"},
        allow_redirects=False,
    )
    check("新增 type=2 菜单成功", r.status_code == 302)
    cur.execute("SELECT id FROM access WHERE url=%s AND type=2", ("test/list",))
    menu_id = cur.fetchone()[0]

    # 新增 type=3 操作（挂菜单下）
    r = s.post(
        f"{BASE}/access/doAdd",
        data={"type": "3", "module_id": str(menu_id), "module_name": "", "action_name": "测试操作",
              "url": "test/list/doEdit", "sort": "10", "description": "", "status": "1"},
        allow_redirects=False,
    )
    check("新增 type=3 操作成功", r.status_code == 302)
    cur.execute("SELECT id FROM access WHERE url=%s AND type=3", ("test/list/doEdit",))
    op_id = cur.fetchone()[0]

    # type=3 URL 必填
    r = s.post(
        f"{BASE}/access/doAdd",
        data={"type": "3", "module_id": str(menu_id), "module_name": "", "action_name": "无URL操作",
              "url": "", "sort": "10", "description": "", "status": "1"},
    )
    check("type=3 无 URL 提示「操作类型必须填写 URL」", "操作类型必须填写 URL" in r.text)

    # 编辑
    r = s.get(f"{BASE}/access/edit?id={op_id}")
    check("GET /access/edit 表单页 200", r.status_code == 200)
    r = s.post(
        f"{BASE}/access/doEdit",
        data={"id": str(op_id), "type": "3", "module_id": str(menu_id), "module_name": "",
              "action_name": "测试操作改", "url": "test/list/doEdit2", "sort": "10",
              "description": "", "status": "1"},
        allow_redirects=False,
    )
    check("POST /access/doEdit 修改成功（302 → /access）", r.status_code == 302 and loc_is(r, "/access"))
    cur.execute("SELECT action_name, url FROM access WHERE id=%s", (op_id,))
    check("数据库权限已更新", cur.fetchone() == ("测试操作改", "test/list/doEdit2"))

    # 删除有子级的模块被拒绝
    r = s.get(f"{BASE}/access/delete?id={mod_id}", allow_redirects=False)
    check("删除有子级模块被拒绝并提示「子级」", r.status_code == 302 and "子级" in loc_msg(r), loc_msg(r))

    # 级联删除：操作 → 菜单 → 模块
    r = s.get(f"{BASE}/access/delete?id={op_id}", allow_redirects=False)
    check("删除操作成功", r.status_code == 302)
    r = s.get(f"{BASE}/access/delete?id={menu_id}", allow_redirects=False)
    check("删除菜单成功", r.status_code == 302)
    r = s.get(f"{BASE}/access/delete?id={mod_id}", allow_redirects=False)
    check("删除模块成功", r.status_code == 302)
    cur.execute("SELECT COUNT(*) FROM access WHERE id IN (%s,%s,%s)", (mod_id, menu_id, op_id))
    check("数据库测试权限已全部删除", cur.fetchone()[0] == 0)
    conn.close()


# ============================================================ 功能4：角色授权
def test_auth():
    print("== 功能4：角色授权（为角色分配多个权限） ==")
    conn = db()
    cur = conn.cursor()

    s = new_session()
    login(s, "admin", "123456")

    # 用销售部门(16) 验证授权页
    r = s.get(f"{BASE}/role/auth?id=16")
    check("GET /role/auth?id=16 权限树 200", r.status_code == 200)
    check("权限树包含模块/菜单/操作三层", "角色管理" in r.text and "角色列表" in r.text and "编辑角色" in r.text)

    # 保存一组新授权（先删后插）
    r = s.post(
        f"{BASE}/role/doAuth",
        data=[("id", "16"), ("access_ids", "53"), ("access_ids", "59"),
              ("access_ids", "60"), ("access_ids", "61"), ("access_ids", "62"),
              ("access_ids", "63"), ("access_ids", "64"), ("access_ids", "67")],
        allow_redirects=False,
    )
    check("POST /role/doAuth 保存成功（302 → /role）", r.status_code == 302 and loc_is(r, "/role"))

    cur.execute("SELECT access_id FROM role_access WHERE role_id=16 ORDER BY access_id")
    saved = [r0[0] for r0 in cur.fetchall()]
    expect = [53, 59, 60, 61, 62, 63, 64, 67]
    check("role_access 与勾选项完全一致（无残留无重复）", saved == expect, f"saved={saved}")

    # 空授权：清空
    r = s.post(f"{BASE}/role/doAuth", data=[("id", "16")], allow_redirects=False)
    check("POST /role/doAuth 清空授权成功", r.status_code == 302)
    cur.execute("SELECT COUNT(*) FROM role_access WHERE role_id=16")
    check("role_access 已清空", cur.fetchone()[0] == 0)

    # 恢复原授权：角色16 = 角色管理(53) + 权限管理(63) 全套（对应 AC-011 期望菜单）
    restore = [53, 59, 60, 61, 62, 78, 79, 80, 81, 63, 64, 67, 82, 83, 84, 85]
    r = s.post(f"{BASE}/role/doAuth", data=[("id", "16")] + [("access_ids", str(a)) for a in restore], allow_redirects=False)
    check("恢复角色16 原授权", r.status_code == 302)
    cur.execute("SELECT COUNT(*) FROM role_access WHERE role_id=16")
    check("角色16 授权恢复完成", cur.fetchone()[0] == len(restore))

    # 超级管理员角色(9) 授权页提示但可保存
    r = s.get(f"{BASE}/role/auth?id=9")
    check("角色9 授权页有安全提示", "安全" in r.text or "谨慎" in r.text)
    conn.close()


# ============================================================ 功能5：权限校验
def test_permission():
    print("== 功能5：权限校验（登录/越权拦截） ==")
    # 未登录访问后台 → 302 /login
    s = new_session()
    r = s.get(f"{BASE}/manager", allow_redirects=False)
    check("未登录访问 /manager → 302 /login", r.status_code == 302 and r.headers.get("location") == "/login")

    # zhangsan（软件部门14）：可访问 manager，不可访问 access
    s = new_session()
    r = login(s, "zhangsan", "123456")
    check("zhangsan 登录成功", r.status_code == 302)
    r = s.get(f"{BASE}/manager")
    check("zhangsan 访问 /manager → 200", r.status_code == 200)
    r = s.get(f"{BASE}/access")
    check("zhangsan 访问 /access → 403", r.status_code == 403)
    r = s.get(f"{BASE}/role")
    check("zhangsan 访问 /role → 200", r.status_code == 200)
    # zhangsan 不能执行权限新增
    r = s.post(f"{BASE}/access/doAdd", data={"type": "1", "module_id": "0", "module_name": "越权测试",
              "action_name": "", "url": "", "sort": "200", "description": "", "status": "1"})
    check("zhangsan POST /access/doAdd → 403", r.status_code == 403)

    # lisi（销售部门16）：可访问 access，不可访问 manager
    s = new_session()
    r = login(s, "lisi", "123456")
    check("lisi 登录成功", r.status_code == 302)
    r = s.get(f"{BASE}/access")
    check("lisi 访问 /access → 200", r.status_code == 200)
    r = s.get(f"{BASE}/manager")
    check("lisi 访问 /manager → 403", r.status_code == 403)

    # admin（超管）可访问一切
    s = new_session()
    login(s, "admin", "123456")
    r = s.get(f"{BASE}/access")
    check("admin 访问 /access → 200", r.status_code == 200)
    r = s.get(f"{BASE}/manager")
    check("admin 访问 /manager → 200", r.status_code == 200)
    r = s.get(f"{BASE}/role")
    check("admin 访问 /role → 200", r.status_code == 200)

    # 登录失败统一提示
    s = new_session()
    r = login(s, "admin", "wrongpass")
    check("错误密码提示「用户名或密码错误」", "用户名或密码错误" in r.text)
    s = new_session()
    r = login(s, "nobody", "123456")
    check("不存在用户提示「用户名或密码错误」", "用户名或密码错误" in r.text)


# ============================================================ 功能6.5：轮播图管理
def test_focus():
    print("== 功能6.5：轮播图管理（增删改查 + 图片上传 + 权限） ==")
    # 未登录访问 → 302 /login
    r = new_session().get(f"{BASE}/focus", allow_redirects=False)
    check("未登录访问 /focus → 302 /login", r.status_code == 302 and r.headers.get("location") == "/login")

    # 未授权用户访问 → 403
    s = new_session()
    login(s, "zhangsan", "123456")  # 软件部门，无轮播图权限
    check("未授权用户访问 /focus → 403", s.get(f"{BASE}/focus").status_code == 403)
    check("未授权用户 POST /focus/doAdd → 403",
          s.post(f"{BASE}/focus/doAdd", data={"title": "越权", "focus_type": "1", "focus_img": "",
                                               "link": "", "sort": "100", "status": "1"}).status_code == 403)

    s = new_session()
    login(s, "admin", "123456")

    # 列表（预置数据）
    r = s.get(f"{BASE}/focus")
    check("GET /focus 列表 200", r.status_code == 200)
    check("列表包含预置轮播图", "小米手机" in r.text and "小米电视" in r.text)
    check("列表显示类型名（PC 端轮播）", "PC 端轮播" in r.text)

    # 增加表单
    r = s.get(f"{BASE}/focus/add")
    check("GET /focus/add 表单页 200", r.status_code == 200)
    check("表单包含类型下拉与上传按钮", "轮播类型" in r.text and "上传图片" in r.text)

    # 新增
    r = s.post(f"{BASE}/focus/doAdd",
               data={"title": "测试轮播A", "focus_type": "1", "focus_img": "",
                     "link": "https://example.com", "sort": "50", "status": "1"},
               allow_redirects=False)
    check("POST /focus/doAdd 新增成功（302 → /focus）", r.status_code == 302 and loc_is(r, "/focus"))

    # 空标题校验
    r = s.post(f"{BASE}/focus/doAdd",
               data={"title": "", "focus_type": "1", "focus_img": "", "link": "", "sort": "50", "status": "1"})
    check("空标题提示「请输入轮播图标题」", "请输入轮播图标题" in r.text)

    # 非法链接校验
    r = s.post(f"{BASE}/focus/doAdd",
               data={"title": "测试轮播B", "focus_type": "1", "focus_img": "",
                     "link": "not-a-url", "sort": "50", "status": "1"})
    check("非法链接提示「链接需以 http」", "链接需以 http" in r.text)

    # 非法类型校验
    r = s.post(f"{BASE}/focus/doAdd",
               data={"title": "测试轮播B", "focus_type": "9", "focus_img": "", "link": "", "sort": "50", "status": "1"})
    check("非法类型提示「请选择正确的轮播类型」", "请选择正确的轮播类型" in r.text)

    # 数据库断言
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, focus_type, link, sort, status FROM focus WHERE title=%s", ("测试轮播A",))
    row = cur.fetchone()
    check("数据库 focus 表新增记录", row is not None and row[2] == 1 and row[3] == "https://example.com" and row[4] == 50 and row[5] == 1)
    fid = row[0] if row else None

    # 图片上传（1x1 PNG）
    png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    r = s.post(f"{BASE}/focus/upload", files={"file": ("t.png", png, "image/png")})
    check("POST /focus/upload 返回 url", r.status_code == 200 and r.json().get("code") == 0 and r.json().get("url", "").startswith("/static/upload/focus/"))
    img_url = r.json().get("url", "") if r.status_code == 200 else ""
    # 非法扩展名
    r = s.post(f"{BASE}/focus/upload", files={"file": ("t.txt", b"hello", "text/plain")})
    check("上传非图片被拒绝", r.status_code == 200 and r.json().get("code") == 1)

    # 搜索
    r = s.get(f"{BASE}/focus?keyword=测试轮播A")
    check("搜索 keyword=测试轮播A 命中", "测试轮播A" in r.text and "小米手机" not in r.text)

    # 编辑表单预填
    r = s.get(f"{BASE}/focus/edit?id={fid}")
    check("GET /focus/edit 表单页 200 且预填", r.status_code == 200 and "测试轮播A" in r.text)

    # 执行编辑（含上传图片路径 + 切换类型 + 禁用）
    r = s.post(f"{BASE}/focus/doEdit",
               data={"id": str(fid), "title": "测试轮播A改", "focus_type": "2", "focus_img": img_url,
                     "link": "/", "sort": "10", "status": "0"},
               allow_redirects=False)
    check("POST /focus/doEdit 修改成功（302 → /focus）", r.status_code == 302 and loc_is(r, "/focus"))
    cur.execute("SELECT title, focus_type, focus_img, link, sort, status FROM focus WHERE id=%s", (fid,))
    t, ftype, fimg, link, sort, status = cur.fetchone()
    check("数据库轮播图已更新", t == "测试轮播A改" and ftype == 2 and fimg == img_url and link == "/" and sort == 10 and status == 0)

    # 删除
    r = s.get(f"{BASE}/focus/delete?id={fid}", allow_redirects=False)
    check("删除轮播图（302 → /focus）", r.status_code == 302 and loc_is(r, "/focus"))
    cur.execute("SELECT COUNT(*) FROM focus WHERE id=%s", (fid,))
    check("数据库轮播图已删除", cur.fetchone()[0] == 0)
    conn.close()


# ============================================================ 功能7：授权生效全流程
def test_auth_flow():
    print("== 功能7：授权生效全流程（授权→登录生效→撤销→403） ==")
    conn = db()
    cur = conn.cursor()

    # 清理可能残留的旧测试数据
    cur.execute("SELECT id FROM role WHERE title=%s", ("测试角色B",))
    for (rid,) in cur.fetchall():
        cur.execute("DELETE FROM role_access WHERE role_id=%s", (rid,))
        cur.execute("DELETE FROM role WHERE id=%s", (rid,))
    cur.execute("SELECT id FROM manager WHERE username=%s", ("testb",))
    for (mid,) in cur.fetchall():
        cur.execute("DELETE FROM manager WHERE id=%s", (mid,))
    conn.commit()

    try:
        s = new_session()
        login(s, "admin", "123456")

        # 1. 新建角色
        r = s.post(f"{BASE}/role/doAdd",
                   data={"title": "测试角色B", "description": "授权流程测试", "status": "1"},
                   allow_redirects=False)
        check("新增角色「测试角色B」成功", r.status_code == 302 and loc_is(r, "/role"))
        cur.execute("SELECT id FROM role WHERE title=%s", ("测试角色B",))
        rid = cur.fetchone()[0]

        # 2. 新建用户并归属该角色
        r = s.post(f"{BASE}/manager/doAdd",
                   data={"username": "testb", "password": "123456", "mobile": "13800138099",
                         "email": "testb@test.com", "role_id": str(rid), "status": "1"},
                   allow_redirects=False)
        check("新增用户 testb 成功", r.status_code == 302 and loc_is(r, "/manager"))
        cur.execute("SELECT id FROM manager WHERE username=%s", ("testb",))
        mid = cur.fetchone()[0]

        # 3. 授权：角色管理模块(53,59) + 轮播图模块(68,69)
        r = s.post(f"{BASE}/role/doAuth",
                   data=[("id", str(rid)), ("access_ids", "53"), ("access_ids", "59"),
                         ("access_ids", "68"), ("access_ids", "69")],
                   allow_redirects=False)
        check("授权角色B（角色管理+轮播图）成功", r.status_code == 302)
        cur.execute("SELECT COUNT(*) FROM role_access WHERE role_id=%s", (rid,))
        check("role_access 已写入 4 项", cur.fetchone()[0] == 4)

        # 4. testb 登录 → 菜单与访问权限生效
        s2 = new_session()
        login(s2, "testb", "123456")
        r = s2.get(f"{BASE}/")
        sb = r.text[r.text.find('<aside class="sidebar"'):r.text.find("</aside>")]
        check("testb 菜单含 角色管理+轮播图管理", "角色管理" in sb and "轮播图管理" in sb, f"sidebar={sb[:200]}")
        check("testb 访问 /role → 200", s2.get(f"{BASE}/role").status_code == 200)
        check("testb 访问 /focus → 200", s2.get(f"{BASE}/focus").status_code == 200)
        check("testb 访问 /manager → 403（未授权模块）", s2.get(f"{BASE}/manager").status_code == 403)

        # 5. 撤销轮播图授权（保留角色管理）
        r = s.post(f"{BASE}/role/doAuth",
                   data=[("id", str(rid)), ("access_ids", "53"), ("access_ids", "59")],
                   allow_redirects=False)
        check("撤销轮播图授权成功", r.status_code == 302)
        cur.execute("SELECT COUNT(*) FROM role_access WHERE role_id=%s", (rid,))
        check("role_access 剩 2 项", cur.fetchone()[0] == 2)

        # 6. 受影响用户下次登录生效：testb 重新登录 → 轮播图菜单消失 + /focus 403
        s3 = new_session()
        login(s3, "testb", "123456")
        r = s3.get(f"{BASE}/")
        sb = r.text[r.text.find('<aside class="sidebar"'):r.text.find("</aside>")]
        check("重新登录后菜单不再含 轮播图管理", "轮播图管理" not in sb)
        check("重新登录后 /role → 200", s3.get(f"{BASE}/role").status_code == 200)
        r = s3.get(f"{BASE}/focus")
        check("重新登录后 /focus → 403", r.status_code == 403)
    finally:
        # 清理测试数据
        cur.execute("SELECT id FROM role WHERE title=%s", ("测试角色B",))
        for (rid,) in cur.fetchall():
            cur.execute("SELECT id FROM manager WHERE role_id=%s", (rid,))
            for (mm,) in cur.fetchall():
                cur.execute("DELETE FROM manager WHERE id=%s", (mm,))
            cur.execute("DELETE FROM role_access WHERE role_id=%s", (rid,))
            cur.execute("DELETE FROM role WHERE id=%s", (rid,))
        conn.commit()
    conn.close()
    print("  -- 测试数据已清理")


# ============================================================ 功能6：动态菜单
def test_menu():
    print("== 功能6：动态菜单（按角色生成） ==")
    def sidebar_text(html: str) -> str:
        """提取左侧菜单区域 HTML（仅断言侧边栏，避免首页内容区干扰）。"""
        start = html.find('<aside class="sidebar"')
        end = html.find("</aside>", start)
        return html[start:end] if start != -1 and end != -1 else html

    def menu_names(html: str) -> list:
        text = sidebar_text(html)
        return [n for n in ["管理员管理", "角色管理", "权限管理", "轮播图管理"] if n in text]

    # admin：全量 4 模块
    s = new_session()
    login(s, "admin", "123456")
    r = s.get(f"{BASE}/")
    names = menu_names(r.text)
    check("admin 菜单包含全部 4 模块", set(names) == {"管理员管理", "角色管理", "权限管理", "轮播图管理"}, f"names={names}")
    check("admin 菜单包含二级菜单（管理员列表/增加管理员）", "管理员列表" in sidebar_text(r.text) and "增加管理员" in sidebar_text(r.text))

    # zhangsan：管理员管理 + 角色管理，无权限管理
    s = new_session()
    login(s, "zhangsan", "123456")
    r = s.get(f"{BASE}/")
    names = menu_names(r.text)
    check("zhangsan 菜单含 管理员管理+角色管理", {"管理员管理", "角色管理"} <= set(names), f"names={names}")
    sb = sidebar_text(r.text)
    check("zhangsan 菜单不含 权限管理/轮播图管理", "权限管理" not in sb and "轮播图管理" not in sb)

    # lisi：角色管理 + 权限管理，无管理员管理
    s = new_session()
    login(s, "lisi", "123456")
    r = s.get(f"{BASE}/")
    names = menu_names(r.text)
    check("lisi 菜单含 角色管理+权限管理", {"角色管理", "权限管理"} <= set(names), f"names={names}")
    sb = sidebar_text(r.text)
    check("lisi 菜单不含 管理员管理/轮播图管理", "管理员管理" not in sb and "轮播图管理" not in sb)

    # type=3 操作不出现在菜单
    s = new_session()
    login(s, "admin", "123456")
    r = s.get(f"{BASE}/")
    check("菜单不含 type=3 操作项", "编辑管理员" not in sidebar_text(r.text))

    # 未授权 URL 返回 403 页面（zhangsan 访问权限管理列表）
    s = new_session()
    login(s, "zhangsan", "123456")
    r = s.get(f"{BASE}/access")
    check("zhangsan 访问 /access 返回 403 页面", r.status_code == 403 and "403" in r.text)


FEATURES = {
    "role": test_role,
    "manager": test_manager,
    "access": test_access,
    "auth": test_auth,
    "permission": test_permission,
    "menu": test_menu,
    "focus": test_focus,
    "authflow": test_auth_flow,
}


def main():
    feature = sys.argv[1] if len(sys.argv) > 1 else "all"
    if feature == "all":
        for f in FEATURES:
            FEATURES[f]()
            print()
    elif feature in FEATURES:
        FEATURES[feature]()
    else:
        print(f"未知功能：{feature}，可选：{list(FEATURES)}")
        sys.exit(2)

    print("=" * 50)
    print(f"通过 {len(PASS)} 项，失败 {len(FAIL)} 项")
    if FAIL:
        print("失败项：")
        for name in FAIL:
            print(f"  - {name}")
        sys.exit(1)


if __name__ == "__main__":
    main()
