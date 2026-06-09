#!/bin/bash
# 校园论坛 - DevBox 一键部署脚本

set -e  # 遇到错误立即退出

echo "=========================================="
echo "🚀 校园论坛部署脚本 - DevBox 版"
echo "=========================================="

# 1. 检查Python
echo "[1/7] 检查Python环境..."
python3 --version || { echo "❌ 请先安装Python3"; exit 1; }

# 2. 安装依赖
echo "[2/7] 安装Python依赖..."
pip3 install django==5.0.0 pillow gunicorn --user --quiet

# 3. 创建项目目录
echo "[3/7] 创建项目目录..."
mkdir -p ~/campus-forum
cd ~/campus-forum

# 4. 创建Django项目
echo "[4/7] 创建Django项目..."
if [ ! -d "campus_forum" ]; then
    django-admin startproject campus_forum .
fi

# 5. 创建论坛应用
echo "[5/7] 创建论坛应用..."
if [ ! -d "forum" ]; then
    python3 manage.py startapp forum
fi

echo "[6/7] 配置文件已准备好，请手动创建..."
echo ""
echo "✅ 环境准备完成！"
echo "=========================================="
echo "📝 接下来请执行："
echo "   cd ~/campus-forum"
echo "   python3 manage.py migrate"
echo "   python3 manage.py runserver 0.0.0.0:8000"
echo "=========================================="
