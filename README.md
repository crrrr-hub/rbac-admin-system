# RBAC 权限管理系统（rbac_project）

基于 **RBAC（基于角色的访问控制）** 模型实现的后台权限管理系统，采用
**FastAPI + SQLModel + MySQL + Jinja2 服务端渲染** 技术栈。

数据表、预置数据与前端原型均取自 `/05rabc_project` 提供的 `rbac.sql` 与 `admin_static`，
数据库表结构与 `rbac.sql` 原文保持一致。

## 功能特性

| 模块 | 说明 |
| ---- | ---- |
| 登录认证 | 图片验证码（点击刷新）、bcrypt/MD5 双兼容密码校验、连续失败 5 次锁定 60 秒、会话有效期 2 小时 |
| 权限拦截 | 白名单 → 登录态 → 超级管理员短路 → URL 精确匹配，未授权返回 403 页面 |
| 动态菜单 | 依据角色权限生成「模块 → 菜单」两级侧边栏，超级管理员展示全量 |
| 管理员管理 | 列表（搜索/分页）、增加、编辑（密码留空不改）、删除（保护超管与当前账号） |
| 角色管理 | 列表、增加、编辑、删除（有用户占用禁止删除）、树形授权（模块/菜单/操作，先删后插） |
| 权限管理 | 「模块 → 菜单 → 操作」三级树形表格、增加、编辑（URL 变更影响提示）、删除（有子级禁止） |
| 轮播图管理 | P2 占位页（授权后菜单可访问而非 404） |
| 操作日志 | 登录成功/失败、增删改、授权变更写入 `logs/app.log` |

## 目录结构

```
rbac_project/
├── main.py                 # 应用入口
├── requirements.txt
├── db/
│   └── init.sql            # 数据库初始化脚本（基于 rbac.sql）
├── scripts/
│   └── init_db.py          # 一键初始化数据库
├── logs/                   # 运行日志（自动创建）
└── app/
    ├── core/               # 配置 / 数据库 / 安全 / 依赖与中间件
    ├── models/             # SQLModel 数据模型（manager/role/access/role_access/focus）
    ├── services/           # 业务逻辑层
    ├── api/                # 路由层（login/manager/role/access/focus）
    ├── utils/              # 验证码 / 密码 / 分页
    ├── templates/          # Jinja2 模板（layout + 各模块页面）
    └── static/             # css / js（基于 admin_static 原型）
```

## 快速开始

### 1. 安装依赖

```bash
cd rbac_project
pip install -r requirements.txt
```

### 2. 初始化数据库

数据库默认连接配置（如需修改见 `app/core/config.py`）：
`127.0.0.1:3306`，用户 `root`，密码 `123456`，库名 `hongxinrbac`

```bash
# 方式一：脚本一键初始化（推荐）
python scripts/init_db.py

# 方式二：命令行导入
mysql -uroot -p123456 < db/init.sql
```

### 3. 启动服务

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

浏览器访问：<http://127.0.0.1:8000>

### 4. 预置账号

| 账号 | 密码 | 角色 | 说明 |
| ---- | ---- | ---- | ---- |
| admin | 123456 | 超级管理员 | 免权限校验，菜单全量 |
| zhangsan | 123456 | 软件部门 | 管理员管理 + 角色管理权限 |
| lisi | 123456 | 销售部门 | 角色管理 + 权限管理权限 |

> 所有预置账号初始密码为 MD5("123456")；新增/修改密码后使用 bcrypt 存储，
> 登录时自动兼容两种哈希。

## 权限拦截说明

- 白名单：`/login`、`/captcha`、`/static/*`
- 登录即可访问：`/`、`/index`、`/logout`
- 其余请求：超级管理员直接放行；普通管理员按 `access.url` 精确匹配（如 `manager/doAdd`），
  未命中返回 403 页面
- 菜单与 URL 权限在登录时按角色生成并缓存于 Session；角色授权变更后，受影响用户**下次登录**生效

## 生产部署注意

- 修改 `app/core/config.py` 中的 `SECRET_KEY` 为随机长字符串
- 修改数据库连接为生产环境配置
- 建议使用 `uvicorn --workers 4` 或多进程部署；验证码与防爆破计数存于进程内存，
  多进程部署时可替换为 Redis 存储（见 `app/utils/captcha.py` 与 `app/services/auth_service.py`）
