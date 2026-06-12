# 星羽暗夜 Dark Night

羽毛球场地预订系统 — 多门店 · 微信小程序 + H5 · 球场绿主题 · 管理后台

## 技术栈

| 层 | 技术 |
|---|---|
| **前端** | uni-app (Vue 3 + TypeScript) · Pinia · uview-plus · SCSS |
| **后端** | FastAPI · SQLAlchemy 2.0 (async) · JWT · Pydantic v2 |
| **数据库** | SQLite (开发) / PostgreSQL (生产) |
| **缓存** | Redis (验证码 / 订单锁) |
| **部署** | Docker Compose · Nginx |

## 项目结构

```
badminton/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── main.py             # 入口
│   │   ├── core/               # 配置 · 安全 · 数据库
│   │   ├── models/             # SQLAlchemy 模型 (用户/门店/场地/时段/订单)
│   │   ├── schemas/            # Pydantic 请求/响应
│   │   ├── api/                # 路由 (common / wx / admin)
│   │   └── services/           # 业务逻辑
│   ├── requirements.txt
│   └── .env.example
├── frontend/                   # uni-app 前端
│   ├── src/
│   │   ├── pages/              # 13 个页面 (含管理后台)
│   │   ├── components/         # 组件 (NavBar / ShopSelector / WeekStrip / Matrix)
│   │   ├── stores/             # Pinia 状态 (user / shop / admin / booking)
│   │   ├── api/                # 请求封装 (request.ts + 端点模块)
│   │   └── styles/             # 设计 Token (球场绿系统)
│   ├── vite.config.ts          # Vite 配置 (开发代理 /wx /common /admin)
│   ├── pages.json              # 页面路由 + TabBar
│   └── package.json
├── docker-compose.yml
├── nginx.conf
└── README.md
```

## 快速启动

### 1. 后端

```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问 http://127.0.0.1:8000/docs 查看 Swagger API 文档。

### 2. 前端

```bash
cd frontend
npm install

# H5 浏览器开发
npm run dev:h5
```

浏览器访问 **http://127.0.0.1:5173/**（注意使用 `127.0.0.1` 而非 `localhost`）。

```bash
# 微信小程序开发
npm run dev:mp-weixin
```

### 3. Docker 部署

```bash
docker-compose up -d
```

---

## 管理后台

管理后台提供可视化的数据管理能力。

### 访问方式

启动前端 dev server 后，浏览器导航到：

```
http://127.0.0.1:5173/#/pages/admin-login/admin-login
```

### 默认账号

| 用户名 | 密码 |
|--------|------|
| `admin` | `admin123` |

可通过后端 `.env` 中 `ADMIN_USERNAME` / `ADMIN_PASSWORD` 修改。

### 功能

| 功能 | 说明 |
|------|------|
| 仪表盘 | 用户数 / 门店数 / 订单数 / 总收入 统计卡片 |
| 门店列表 | 查看全部门店详情（名称/地址/电话/营业时间/场地数） |
| 新增门店 | 表单创建新门店，支持名称/地址/电话/时间/描述/设施/标签/经纬度 |
| 编辑门店 | 点击展开内联编辑表单，修改后保存 |
| 删除门店 | 确认删除（提示该门店下场地数） |
| 种子数据 | 一键初始化 2 个门店、20 片场地、13 个时段 |

### 种子数据初始化

登录管理后台后，点击仪表盘上的「🌱 初始化种子数据」按钮，自动创建：

- **门店 1**「星羽暗夜 · 中心球馆」— 深圳南山区科技园南路 88 号，12 片场地
- **门店 2**「星羽暗夜 · 宝安分馆」— 深圳宝安区西乡大道 168 号，8 片场地
- **13 个时段** — 08:00 ~ 22:00 整点

也可用命令行：

```bash
# 先登录获取 token
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/admin/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | grep -o '"token":"[^"]*"' | cut -d'"' -f4)

# 初始化
curl -X POST http://127.0.0.1:8000/admin/seed \
  -H "Authorization: Bearer $TOKEN"
```

---

## API 端点

### 管理端 API (`/admin`)

> 除 `/admin/login` 外，所有管理端接口需要 Bearer JWT 鉴权（Token 有效期 12 小时）。

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/admin/login` | 管理员登录 |
| POST | `/admin/dashboard` | 仪表盘统计 |
| POST | `/admin/seed` | 初始化种子数据 |
| POST | `/admin/shops` | 门店列表（含全部字段+场地数） |
| POST | `/admin/shop/create` | 新增门店 |
| POST | `/admin/shop/update` | 更新门店 |
| POST | `/admin/shop/delete` | 删除门店 |

### 用户端 API (`/common` + `/wx`)

| 分类 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 公共 | POST | `/common/get-phone-code` | 获取验证码 |
| 公共 | POST | `/common/phone-code-login` | 手机号登录 |
| 公共 | POST | `/common/get/enum` | 时段枚举 |
| 公共 | POST | `/common/upload/avatar` | 头像上传 |
| 微信 | POST | `/wx/login` | 微信登录 |
| 用户 | POST | `/wx/get/user/info` | 用户资料 |
| 用户 | POST | `/wx/update/user/info` | 更新资料 |
| 门店 | POST | `/wx/get/shops` | 门店列表 |
| 门店 | POST | `/wx/get/shop/detail` | 门店详情 |
| 门店 | POST | `/wx/get/shop/surplus/count` | 每日剩余 |
| 排期 | POST | `/wx/recently/reserve` | 近期可订 |
| 排期 | POST | `/wx/get/site/reserve` | 场地×时间矩阵 |
| 订单 | POST | `/wx/add/order` | 创建订单 |
| 订单 | POST | `/wx/get/order/list` | 订单列表 |
| 订单 | POST | `/wx/get/order/detail` | 订单详情 |
| 订单 | POST | `/wx/get/order/status` | 支付状态轮询 |
| 订单 | POST | `/wx/cancel/order` | 取消/退款 |
| 支付 | POST | `/wx/pay` | 微信支付 |
| 支付 | POST | `/wx/balance/pay` | 余额支付 |
| 预约 | POST | `/wx/get/my/reserve/list` | 我的预约 |
| 预约 | POST | `/wx/get/reserve/detail` | 预约详情 |
| 反馈 | POST | `/wx/add/feedback` | 意见反馈 |

---

## 前端页面

共 13 个页面，底部 TabBar 3 个（首页 / 订单 / 我的）。

| 路由 | 页面 | 说明 |
|------|------|------|
| `pages/index/index` | 首页框架 | NavBar + TabBar 容器 |
| `pages/home/home` | 首页 | 门店卡片 / 未来一周 / 快捷入口 |
| `pages/booking/booking` | 选择场地 | 场地×时间矩阵选场 |
| `pages/confirm/confirm` | 确认订单 | 价格核验 + 提交订单 |
| `pages/order-list/order-list` | 我的订单 | TabBar 页，订单列表 |
| `pages/order-detail/order-detail` | 订单详情 | 含支付状态 / 取消 |
| `pages/login/login` | 登录 | 手机号验证码登录 |
| `pages/mine/mine` | 个人中心 | TabBar 页 |
| `pages/voucher/voucher` | 储值中心 | 余额充值 |
| `pages/feedback/feedback` | 意见反馈 | |
| `pages/settings/settings` | 设置 | |
| `pages/admin-login/admin-login` | 管理登录 | 用户名密码登录 |
| `pages/admin-dashboard/admin-dashboard` | 管理仪表盘 | 统计 + 门店 CRUD |

---

## 设计特色

- **球场绿视觉系统**：主色 `#1B6E54` · 高亮 `#FF5A33` · 背景 `#EAEFE8`
- **场地×时段矩阵**：三态色块（可订 / 已选 / 已订）
- **多门店切换**：NavBar 右侧选择器，底部弹窗式选择
- **服务端核价 + 幂等**：防止重复下单与金额篡改
- **JWT 鉴权**：无状态认证，首页接口支持可选登录
- **管理后台**：独立的可视化后台，门店增删改 + 种子数据一键初始化
