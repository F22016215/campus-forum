#!/bin/bash
echo "🚀 校园论坛部署脚本 - 适用于Sealos DevBox"
echo "=============================================="

# 1. 检查环境
echo "[1/6] 检查Python环境..."
python3 --version || { echo "❌ Python3未安装"; exit 1; }

# 2. 安装依赖
echo "[2/6] 安装Python依赖..."
pip3 install django==5.0.0 pillow gunicorn --user

# 3. 创建项目目录
echo "[3/6] 创建项目目录..."
mkdir -p ~/campus-forum
cd ~/campus-forum

# 4. 提示上传文件
echo "[4/6] 请通过VSCode上传项目文件到 $(pwd)"
echo "   方法：在VSCode文件浏览器中右键 -> 上传文件"
echo "   上传：campus-forum-deploy.zip"
echo ""
read -p "   按回车键继续（请确保已上传文件）..."

# 5. 解压并安装
echo "[5/6] 解压项目文件..."
unzip -o campus-forum-deploy.zip 2>/dev/null || echo "⚠️  未找到zip文件，假设文件已解压"

# 6. 数据库迁移并启动
echo "[6/6] 数据库迁移..."
cd ~/campus-forum
python3 manage.py migrate

echo ""
echo "✅ 部署完成！"
echo "=============================================="
echo "启动命令："
echo "  cd ~/campus-forum"
echo "  python3 manage.py runserver 0.0.0.0:8000"
echo ""
echo "或使用Gunicorn（生产）："
echo "  gunicorn campus_forum.wsgi:application --bind 0.0.0.0:8000"
