# 流光艺境 - 本地部署脚本（PowerShell）
# 将项目打包并部署到服务器

$SERVER = "101.35.120.140"
$USER = "ubuntu"
$PASSWORD = "@Nanxing520"

Write-Host "================================" -ForegroundColor Cyan
Write-Host "流光艺境 - 开始部署到服务器" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# 1. 打包项目
Write-Host "=> 步骤1: 打包项目..." -ForegroundColor Yellow
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$packageName = "lumiart_$timestamp.tar.gz"

Write-Host "  打包文件..." -ForegroundColor Gray

# 使用tar打包（需要安装WSL或Git Bash）
wsl tar --exclude='node_modules' --exclude='.next' --exclude='__pycache__' --exclude='*.pyc' --exclude='.git' --exclude='venv' --exclude='*.log' --exclude='backend' --exclude='.env' --exclude='uploads' -czf $packageName -C . backend_python frontend

Write-Host "  ✓ 打包完成: $packageName" -ForegroundColor Green
Write-Host ""

# 2. 连接服务器并清理旧服务
Write-Host "=> 步骤2: 连接服务器并清理旧服务..." -ForegroundColor Yellow

plink -batch $USER@$SERVER -pw $PASSWORD "bash -c 'sudo pkill -f \"uvicorn.*:3001\" || true; sudo pkill -f \"node.*3000\" || true; sudo pkill -f \"uvicorn.*:8001\" || true; sudo pm2 stop all || true; sudo pm2 delete all || true; echo \"旧服务已停止\"'"

Write-Host "  ✓ 清理完成" -ForegroundColor Green
Write-Host ""

# 3. 上传项目包
Write-Host "=> 步骤3: 上传项目包到服务器..." -ForegroundColor Yellow
pscp -pw $PASSWORD $packageName ${USER}@${SERVER}:/tmp/
Write-Host "  ✓ 上传完成" -ForegroundColor Green
Write-Host ""

# 4. 解压并部署
Write-Host "=> 步骤4: 解压并部署项目..." -ForegroundColor Yellow

plink -batch $USER@$SERVER -pw $PASSWORD "bash -c '
cd /tmp
echo 创建项目目录...
sudo mkdir -p /var/www/lumiart
sudo chown -R ubuntu:ubuntu /var/www/lumiart

echo 备份旧项目...
if [ -d /var/www/lumiart/backend_python ]; then
    sudo mv /var/www/lumiart /var/www/lumiart_backup_$timestamp || true
    sudo mkdir -p /var/www/lumiart
    sudo chown -R ubuntu:ubuntu /var/www/lumiart
fi

echo 解压新项目...
tar -xzf $packageName -C /var/www/lumiart/
rm -f $packageName

echo 设置权限...
sudo chown -R ubuntu:ubuntu /var/www/lumiart
sudo chmod -R 755 /var/www/lumiart

echo ✓ 解压完成
'"

Write-Host "  ✓ 解压完成" -ForegroundColor Green
Write-Host ""

# 5. 安装依赖并启动服务
Write-Host "=> 步骤5: 安装依赖并启动服务..." -ForegroundColor Yellow

plink -batch $USER@$SERVER -pw $PASSWORD "bash -c '
cd /var/www/lumiart

# 创建环境变量文件
echo 创建环境变量...
cat > backend_python/.env << \"ENVEOF\"
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=Wcr@020214
DB_NAME=lumiart

JWT_SECRET=sora2-video-platform-secret-key-2024-production
JWT_EXPIRES_IN=7d

SORA_API_HOST=https://grsai.dakka.com.cn
SORA_API_KEY=sk-HmO2hMDz7FoSZO1JR6CXSH4g6sj1J7kp

MINIMAX_API_KEY=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9
MINIMAX_GROUP_ID=1867792971514208256

QWEN_API_KEY=ms-c10fd4ae-04d1-4aef-8a3e-c3c334f36cfc
QWEN_API_BASE=https://api-inference.modelscope.cn/v1
QWEN_MODEL=Qwen/Qwen3-VL-235B-A22B-Instruct

PORT=3001
SERVER_PUBLIC_URL=https://lumiart.cloud
NODE_ENV=production
UPLOAD_DIR=/var/www/lumiart/uploads
UPLOAD_URL_PREFIX=https://lumiart.cloud/uploads

REDIS_HOST=localhost
REDIS_PORT=6379

CORS_ORIGINS=[\"https://lumiart.cloud\",\"http://localhost:3000\"]
ENVEOF

# 创建上传目录
echo 创建上传目录...
mkdir -p uploads/images uploads/videos
chmod -R 755 uploads

# 安装Python依赖
echo 安装Python依赖...
cd backend_python
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
echo ✓ Python依赖安装完成

# 启动后端
echo 启动后端服务...
nohup uvicorn app.main:app --host 0.0.0.0 --port 3001 > /var/www/lumiart/backend.log 2>&1 &
echo \$! > /var/www/lumiart/backend.pid
echo ✓ 后端服务已启动 (端口3001)

# 安装前端依赖
echo 安装前端依赖...
cd /var/www/lumiart/frontend
npm install > /dev/null 2>&1
echo ✓ 前端依赖安装完成

# 构建前端
echo 构建前端...
npm run build > /dev/null 2>&1
echo ✓ 前端构建完成

# 启动前端
echo 启动前端服务...
npm install -g pm2 > /dev/null 2>&1
pm2 stop lumiart-frontend 2>/dev/null || true
pm2 delete lumiart-frontend 2>/dev/null || true
pm2 start npm --name lumiart-frontend -- start
pm2 save
echo ✓ 前端服务已启动 (端口3000)

# 配置Nginx
echo 配置Nginx...
sudo tee /etc/nginx/sites-available/lumiart.cloud > /dev/null << \"NGINXEOF\"
server {
    listen 80;
    listen [::]:80;
    server_name lumiart.cloud www.lumiart.cloud;

    client_max_body_size 100M;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection \"upgrade\";
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /api {
        proxy_pass http://localhost:3001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection \"upgrade\";
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    location /uploads {
        alias /var/www/lumiart/uploads;
        expires 30d;
        add_header Cache-Control \"public, immutable\";
        access_log off;
    }
}
NGINXEOF

sudo ln -sf /etc/nginx/sites-available/lumiart.cloud /etc/nginx/sites-enabled/ || true
sudo nginx -t && sudo systemctl reload nginx
echo ✓ Nginx配置完成

echo
echo ================================
echo ✅ 部署完成！
echo ================================
echo 访问地址: https://lumiart.cloud
echo 后端API: https://lumiart.cloud/api
echo ================================
'"

Write-Host ""
Write-Host "================================" -ForegroundColor Green
Write-Host "✅ 部署完成！" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""
Write-Host "访问地址: https://lumiart.cloud" -ForegroundColor Cyan
Write-Host "后端API: https://lumiart.cloud/api" -ForegroundColor Cyan
Write-Host ""
Write-Host "查看日志:" -ForegroundColor Yellow
Write-Host "  后端: plink -batch $USER@$SERVER -pw $PASSWORD 'tail -f /var/www/lumiart/backend.log'" -ForegroundColor Gray
Write-Host "  前端: plink -batch $USER@$SERVER -pw $PASSWORD 'pm2 logs lumiart-frontend'" -ForegroundColor Gray
Write-Host ""

# 清理本地打包文件
Remove-Item $packageName -Force
