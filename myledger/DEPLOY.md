# MyLedger 记账应用 - 部署指南

## 前提条件

- 一台腾讯云 Lighthouse 实例（Ubuntu 22.04 或更高）
- 安全组已开放 80 端口（HTTP）

## 方式一：一键部署（推荐）

在 Lighthouse 的远程终端中执行：

```bash
# 上传 deploy.sh 到服务器后
chmod +x deploy.sh
sudo bash deploy.sh
```

## 方式二：手动部署

### 步骤 1：SSH 连接服务器

```bash
ssh root@<你的服务器IP>
```

### 步骤 2：安装依赖

```bash
apt update && apt install -y python3 python3-pip python3-venv nginx mysql-server git
```

### 步骤 3：配置 MySQL

```bash
systemctl start mysql
mysql -u root <<'SQL'
CREATE DATABASE IF NOT EXISTS myledger CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'myledger'@'localhost' IDENTIFIED BY 'MyLedger@2026!';
GRANT ALL PRIVILEGES ON myledger.* TO 'myledger'@'localhost';
FLUSH PRIVILEGES;
SQL
```

### 步骤 4：部署代码

将整个 myledger 目录上传到 `/opt/myledger`：

```bash
# 在服务器上创建目录
mkdir -p /opt/myledger

# 在本地用 scp 上传（在本地终端执行）
scp -r myledger/* root@<服务器IP>:/opt/myledger/
```

### 步骤 5：创建 .env 配置

```bash
cat > /opt/myledger/backend/.env <<'EOF'
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=myledger
DB_PASSWORD=MyLedger@2026!
DB_NAME=myledger
SECRET_KEY=myledger-prod-secret-change-me-$(openssl rand -hex 8)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
APP_NAME=MyLedger API
APP_VERSION=1.0.0
EOF
```

### 步骤 6：安装 Python 依赖并初始化

```bash
cd /opt/myledger/backend
python3 -m venv venv
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

# 初始化数据库
venv/bin/python -c "
import sys; sys.path.insert(0, '.')
from app.database import init_db, SessionLocal
from app.models.category import Category
from app.services.init_categories import PRESET_CATEGORIES

init_db()
print('表已创建')

db = SessionLocal()
try:
    existing = db.query(Category).filter(Category.is_preset == True).count()
    if existing == 0:
        for c in PRESET_CATEGORIES:
            db.add(Category(name=c['name'], type=c['type'], icon=c['icon'],
                color=c['color'], is_preset=True, user_id=None, sort_order=c['sort_order']))
        db.commit()
        print(f'已初始化 {len(PRESET_CATEGORIES)} 条预设分类')
    else:
        print('预设分类已存在')
finally:
    db.close()
"
```

### 步骤 7：创建后端服务

```bash
cat > /etc/systemd/system/myledger.service <<'EOF'
[Unit]
Description=MyLedger FastAPI Backend
After=network.target mysql.service
Wants=mysql.service

[Service]
Type=simple
User=root
WorkingDirectory=/opt/myledger/backend
ExecStart=/opt/myledger/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now myledger
```

### 步骤 8：配置 Nginx

```bash
cat > /etc/nginx/sites-available/myledger <<'EOF'
server {
    listen 80;
    server_name _;

    location / {
        root /opt/myledger/frontend;
        index login.html index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
EOF

rm -f /etc/nginx/sites-enabled/default
ln -s /etc/nginx/sites-available/myledger /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```

### 步骤 9：验证

```bash
# 检查服务状态
systemctl status myledger
systemctl status nginx

# 测试 API
curl http://localhost:8000/
curl http://localhost:8000/api/categories

# 访问 http://<服务器IP> 即可看到登录页面
```

## 访问

部署完成后，浏览器打开 `http://<你的服务器公网IP>` 即可使用。

- 首次使用需注册账号
- 所有数据存储在你的服务器 MySQL 中
- 如需 HTTPS，可后续配置 SSL 证书
