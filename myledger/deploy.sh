#!/bin/bash
# ==========================================
# MyLedger 一键部署脚本 (Ubuntu 22.04+)
# 用法: chmod +x deploy.sh && sudo bash deploy.sh
# ==========================================
set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { echo -e "${GREEN}[INFO]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }

APP_DIR="/opt/myledger"
VENV_DIR="$APP_DIR/venv"
BACKEND_DIR="$APP_DIR/backend"
FRONTEND_DIR="$APP_DIR/frontend"
SERVICE_NAME="myledger"

# ---------- 1. 系统更新 ----------
log "更新系统包..."
apt update -y && apt upgrade -y

# ---------- 2. 安装依赖 ----------
log "安装系统依赖..."
apt install -y python3 python3-pip python3-venv nginx mysql-server git

# ---------- 3. 启动 MySQL ----------
log "配置 MySQL..."
systemctl enable mysql
systemctl start mysql

# 创建数据库和用户（幂等）
mysql -u root <<'EOSQL'
CREATE DATABASE IF NOT EXISTS myledger CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'myledger'@'localhost' IDENTIFIED BY 'MyLedger@2026!';
GRANT ALL PRIVILEGES ON myledger.* TO 'myledger'@'localhost';
FLUSH PRIVILEGES;
EOSQL

log "MySQL 数据库创建完成"

# ---------- 4. 部署应用代码 ----------
log "部署应用代码..."
mkdir -p $APP_DIR

# 如果通过 git clone，使用 git；否则手动复制
if [ -d "$APP_DIR/.git" ]; then
    cd $APP_DIR && git pull
else
    # 首次部署：从当前目录复制（假设脚本和代码在同一目录）
    SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
    if [ "$SCRIPT_DIR" != "$APP_DIR" ]; then
        cp -r "$SCRIPT_DIR/backend" "$APP_DIR/"
        cp -r "$SCRIPT_DIR/frontend" "$APP_DIR/"
    fi
fi

# ---------- 5. 创建 .env 配置 ----------
log "创建生产环境配置..."
cat > $BACKEND_DIR/.env <<EOF
# 数据库
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=myledger
DB_PASSWORD=MyLedger@2026!
DB_NAME=myledger

# JWT
SECRET_KEY=myledger-prod-secret-$(openssl rand -hex 16)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# 应用
APP_NAME=MyLedger API
APP_VERSION=1.0.0
EOF

# ---------- 6. 安装 Python 依赖 ----------
log "安装 Python 依赖..."
python3 -m venv $VENV_DIR
$VENV_DIR/bin/pip install --upgrade pip
$VENV_DIR/bin/pip install -r $BACKEND_DIR/requirements.txt

# ---------- 7. 初始化数据库（建表 + 预设分类） ----------
log "初始化数据库表和预设分类..."
cd $BACKEND_DIR
$VENV_DIR/bin/python -c "
import sys
sys.path.insert(0, '.')
from app.database import init_db, SessionLocal
from app.models.user import User
from app.models.category import Category
from app.models.bill import Bill
from app.models.budget import Budget

# 建表
init_db()
print('数据库表已创建')

# 初始化预设分类
from app.services.init_categories import PRESET_CATEGORIES
db = SessionLocal()
try:
    existing = db.query(Category).filter(Category.is_preset == True).count()
    if existing == 0:
        for cat_data in PRESET_CATEGORIES:
            category = Category(
                name=cat_data['name'], type=cat_data['type'],
                icon=cat_data['icon'], color=cat_data['color'],
                is_preset=True, user_id=None, sort_order=cat_data['sort_order'],
            )
            db.add(category)
        db.commit()
        print(f'已初始化 {len(PRESET_CATEGORIES)} 条预设分类')
    else:
        print(f'预设分类已存在（{existing} 条），跳过')
finally:
    db.close()
"

# ---------- 8. 创建 systemd 服务 ----------
log "创建 systemd 服务..."
cat > /etc/systemd/system/$SERVICE_NAME.service <<EOF
[Unit]
Description=MyLedger FastAPI Backend
After=network.target mysql.service
Wants=mysql.service

[Service]
Type=simple
User=root
WorkingDirectory=$BACKEND_DIR
Environment=PATH=$VENV_DIR/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=$VENV_DIR/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable $SERVICE_NAME
systemctl restart $SERVICE_NAME

# ---------- 9. 配置 Nginx ----------
log "配置 Nginx 反向代理..."
SERVER_IP=$(curl -s http://checkip.amazonaws.com 2>/dev/null || hostname -I | awk '{print $1}')

cat > /etc/nginx/sites-available/$SERVICE_NAME <<EOF
server {
    listen 80;
    server_name $SERVER_IP;

    # 前端静态文件
    location / {
        root $FRONTEND_DIR;
        index login.html index.html;
        try_files \$uri \$uri/ /index.html;
    }

    # API 反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000/api/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

# 启用站点
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/$SERVICE_NAME /etc/nginx/sites-enabled/

# 测试并重载 Nginx
nginx -t && systemctl reload nginx

# ---------- 10. 开放防火墙 ----------
log "配置防火墙..."
if command -v ufw &> /dev/null; then
    ufw allow 80/tcp
    ufw allow 22/tcp
    ufw --force enable
fi

# ---------- 完成 ----------
log "========================================="
log "  MyLedger 部署完成！"
log "  访问地址: http://$SERVER_IP"
log "  API 地址: http://$SERVER_IP/api"
log "========================================="
log "  后端服务状态: systemctl status $SERVICE_NAME"
log "  后端日志: journalctl -u $SERVICE_NAME -f"
log "  Nginx 日志: tail -f /var/log/nginx/access.log"
