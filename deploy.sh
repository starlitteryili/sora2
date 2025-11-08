#!/bin/bash

# 流光艺境 - 服务器部署脚本
# 服务器: 101.35.120.140
# 域名: lumiart.cloud

set -e

echo "================================"
echo "流光艺境 - 开始部署"
echo "================================"

# 1. 停止旧服务
echo "=> 步骤1: 停止旧服务..."
sudo pkill -f "uvicorn.*:3001" || true
sudo pkill -f "node.*3000" || true
sudo pkill -f "uvicorn.*:8001" || true
sudo pm2 stop all || true
sudo pm2 delete all || true

# 2. 清理旧目录
echo "=> 步骤2: 清理旧项目..."
sudo rm -rf /var/www/lumiart/old_backup || true
if [ -d "/var/www/lumiart" ]; then
    sudo mv /var/www/lumiart /var/www/lumiart_backup_$(date +%Y%m%d_%H%M%S)
fi

# 3. 创建项目目录
echo "=> 步骤3: 创建项目目录..."
sudo mkdir -p /var/www/lumiart
sudo chown -R ubuntu:ubuntu /var/www/lumiart

# 4. 上传项目文件（由本地执行）
echo "=> 步骤4: 等待项目文件上传..."
# 这一步在本地执行 scp

# 5. 安装Python依赖
echo "=> 步骤5: 安装Python依赖..."
cd /var/www/lumiart/backend_python
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 6. 安装Node依赖
echo "=> 步骤6: 安装Node依赖..."
cd /var/www/lumiart/frontend
npm install

# 7. 构建前端
echo "=> 步骤7: 构建前端..."
npm run build

# 8. 配置环境变量
echo "=> 步骤8: 配置环境变量..."
cd /var/www/lumiart/backend_python
cat > .env << 'EOF'
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=lumiart

# JWT配置
JWT_SECRET=sora2-video-platform-secret-key-2024-production
JWT_EXPIRES_IN=7d

# Sora API
SORA_API_HOST=https://grsai.dakka.com.cn
SORA_API_KEY=your_sora_api_key

# MiniMax
MINIMAX_API_KEY=your_minimax_key
MINIMAX_GROUP_ID=your_group_id

# Qwen VL
QWEN_API_KEY=ms-c10fd4ae-04d1-4aef-8a3e-c3c334f36cfc
QWEN_API_BASE=https://api-inference.modelscope.cn/v1
QWEN_MODEL=Qwen/Qwen3-VL-235B-A22B-Instruct

# 服务器配置
PORT=3001
SERVER_PUBLIC_URL=https://lumiart.cloud
NODE_ENV=production
UPLOAD_DIR=/var/www/lumiart/uploads
UPLOAD_URL_PREFIX=https://lumiart.cloud/uploads

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# CORS
CORS_ORIGINS=["https://lumiart.cloud"]
EOF

# 9. 创建上传目录
echo "=> 步骤9: 创建上传目录..."
mkdir -p /var/www/lumiart/uploads/images
mkdir -p /var/www/lumiart/uploads/videos
chmod -R 755 /var/www/lumiart/uploads

# 10. 配置Nginx
echo "=> 步骤10: 配置Nginx..."
sudo tee /etc/nginx/sites-available/lumiart.cloud << 'EOF'
server {
    listen 80;
    listen [::]:80;
    server_name lumiart.cloud www.lumiart.cloud;

    # 上传文件大小限制
    client_max_body_size 100M;

    # 前端静态文件
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 后端API
    location /api {
        proxy_pass http://localhost:3001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 超时设置（视频生成可能需要较长时间）
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # 上传文件静态访问
    location /uploads {
        alias /var/www/lumiart/uploads;
        expires 30d;
        add_header Cache-Control "public, immutable";
        access_log off;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/lumiart.cloud /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# 11. 启动后端服务
echo "=> 步骤11: 启动后端服务..."
cd /var/www/lumiart/backend_python
source venv/bin/activate
nohup uvicorn app.main:app --host 0.0.0.0 --port 3001 > /var/www/lumiart/backend.log 2>&1 &

# 12. 启动前端服务
echo "=> 步骤12: 启动前端服务..."
cd /var/www/lumiart/frontend
npm install pm2 -g
pm2 start npm --name "lumiart-frontend" -- start
pm2 startup
pm2 save

echo ""
echo "================================"
echo "✅ 部署完成！"
echo "================================"
echo "访问地址: https://lumiart.cloud"
echo "后端API: https://lumiart.cloud/api"
echo "================================"
echo ""
echo "查看日志:"
echo "  后端: tail -f /var/www/lumiart/backend.log"
echo "  前端: pm2 logs lumiart-frontend"
echo ""

