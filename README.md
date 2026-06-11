# 星羽暗夜 Dark Night

羽毛球场地预订系统 — 多门店 · 微信小程序 + H5 · 浅色球场绿主题

## 技术栈

| 层 | 技术 |
|---|---|
| **前端** | uni-app (Vue 3 + TypeScript) · Pinia · uview-plus · SCSS |
| **后端** | FastAPI · SQLAlchemy 2.0 (async) · JWT |
| **数据库** | SQLite (开发) / PostgreSQL (生产) |
| **缓存** | Redis (验证码 / 订单锁) |
| **部署** | Docker Compose · Nginx |

## 项目结构

```
badminton/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── main.py            # 入口
│   │   ├── core/              # 配置 · 安全 · 数据库
│   │   ├── models/            # SQLAlchemy 模型
│   │   ├── schemas/           # Pydantic 请求/响应
│   │   ├── api/               # 路由 (common/wx/admin)
│   │   └── services/          # 业务逻辑
│   ├── requirements.txt
│   └── .env.example
├── frontend/                   # uni-app 前端
│   ├── src/
│   │   ├── pages/             # 页面
│   │   ├── components/        # 组件 (矩阵/周条/门店选择等)
│   │   ├── stores/            # Pinia 状态 (user/shop/booking)
│   │   ├── api/               # 请求拦截器 + 22 个端点
│   │   ├── utils/             # 工具函数
│   │   └── styles/            # 设计 Token (球场绿系统)
│   ├── vite.config.ts         # Vite 配置 (含开发代理)
│   ├── pages.json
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

### 2. 初始化种子数据

```bash
curl -X POST http://127.0.0.1:8000/admin/seed
```

创建 2 个门店、20 片场地、13 个时段。

### 3. 前端

```bash
cd frontend
npm install

# H5 浏览器开发
npm run dev:h5
```

前端 Dev Server 已配置代理，`/wx` 和 `/common` 请求自动转发到后端 `127.0.0.1:8000`，无需处理跨域。

浏览器访问 **http://127.0.0.1:5173/**（注意使用 `127.0.0.1` 而非 `localhost`，避免 IPv4/IPv6 双栈解析问题）。

```bash
# 微信小程序开发
npm run dev:mp-weixin
```

### 4. Docker 部署

```bash
docker-compose up -d
```

## API 端点

| 分类 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 公共 | POST | /common/get-phone-code | 验证码 |
| 公共 | POST | /common/phone-code-login | 手机登录 |
| 公共 | POST | /common/get/enum | 时段枚举 |
| 公共 | POST | /common/upload/avatar | 头像上传 |
| 微信 | POST | /wx/login | 微信登录 |
| 用户 | POST | /wx/get/user/info | 用户资料 |
| 用户 | POST | /wx/update/user/info | 更新资料 |
| 门店 | POST | /wx/get/shops | 门店列表 |
| 门店 | POST | /wx/get/shop/detail | 门店详情 |
| 门店 | POST | /wx/get/shop/surplus/count | 每日剩余 |
| 排期 | POST | /wx/recently/reserve | 近期可订 |
| 排期 | POST | /wx/get/site/reserve | **场地×时间矩阵** |
| 订单 | POST | /wx/add/order | 创建订单 |
| 订单 | POST | /wx/get/order/list | 订单列表 |
| 订单 | POST | /wx/get/order/detail | 订单详情 |
| 订单 | POST | /wx/get/order/status | 支付状态轮询 |
| 订单 | POST | /wx/cancel/order | 取消/退款 |
| 支付 | POST | /wx/pay | 微信支付 |
| 支付 | POST | /wx/balance/pay | 余额支付 |
| 预约 | POST | /wx/get/my/reserve/list | 我的预约 |
| 预约 | POST | /wx/get/reserve/detail | 预约详情 |
| 反馈 | POST | /wx/add/feedback | 意见反馈 |

## 设计特色

- **球场绿视觉系统**：主色 `#1B6E54` · 高亮 `#FF5A33`
- **场地×时段矩阵**：三态色块（可订 / 已选 / 已订）
- **多门店切换**：底部弹窗式选择器
- **服务端核价 + 幂等**：防止重复下单与金额篡改
- **JWT 鉴权**：无状态认证，首页接口支持可选登录
