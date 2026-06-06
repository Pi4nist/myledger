# MyLedger — 个人记账本与消费分析平台

基于 **Python + FastAPI + MySQL + 原生前端** 的轻量级个人财务管理平台。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11+ / FastAPI / SQLAlchemy 2.0 |
| 数据库 | MySQL 8.0 |
| 前端 | 原生 HTML/CSS/JS + ECharts |
| 数据分析 | NumPy + Pandas |

## 快速开始

### 1. 环境准备

- Python 3.11+
- MySQL 8.0
- Git

### 2. 创建数据库

```sql
CREATE DATABASE myledger DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 4. 配置数据库

编辑 `backend/app/config.py`，修改数据库连接信息：

```python
DB_HOST: str = "127.0.0.1"
DB_PORT: int = 3306
DB_USER: str = "root"
DB_PASSWORD: str = "your_password"
DB_NAME: str = "myledger"
```

或创建 `.env` 文件：

```
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=myledger
SECRET_KEY=your-secret-key
```

### 5. 初始化系统预设分类

```bash
cd backend
python -m app.services.init_categories
```

### 6. 启动后端

```bash
cd backend
python run.py
```

API 文档地址：http://localhost:8000/docs

### 7. 启动前端

直接用浏览器打开 `frontend/login.html`，或使用任意静态文件服务器：

```bash
cd frontend
python -m http.server 3000
```

然后访问：http://localhost:3000/login.html

## 项目结构

```
myledger/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # SQLAlchemy 模型
│   │   ├── schemas/             # Pydantic 模型
│   │   ├── routers/             # API 路由
│   │   ├── services/            # 业务逻辑 + 数据分析
│   │   └── utils/               # 工具函数
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── login.html               # 登录/注册
│   ├── index.html               # 仪表盘首页
│   ├── bills.html               # 账单管理
│   ├── analysis.html            # 分析面板
│   ├── categories.html          # 分类管理
│   ├── settings.html            # 个人设置
│   ├── css/style.css
│   └── js/
│       ├── api.js               # API 封装
│       └── auth.js              # 认证逻辑
├── data/
│   └── init_categories.sql      # 初始分类数据
├── 需求文档.md
└── README.md
```

## 功能清单

- ✅ 用户注册/登录（JWT 认证）
- ✅ 账单 CRUD（增删改查 + 分页筛选搜索）
- ✅ 分类管理（系统预设 + 自定义）
- ✅ 仪表盘（月度总览 + 趋势图 + 饼图）
- ✅ 分析面板（趋势、占比、排行、热力图、环比分析）
- ✅ 月度预算设置
- ✅ 修改密码
- ✅ 数据分析（NumPy + Pandas）
