#!/bin/bash
# ============================================
# 校园论坛 - DevBox 一键部署脚本
# ============================================

set -e  # 遇到错误立即退出

echo "=========================================="
echo "🚀 校园论坛部署脚本"
echo "=========================================="

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 1. 检查Python环境
echo -e "${YELLOW}[1/8]${NC} 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3未安装，正在安装...${NC}"
    apt update && apt install -y python3 python3-pip python3-venv
fi
python3 --version

# 2. 安装依赖
echo -e "${YELLOW}[2/8]${NC} 安装Python依赖..."
pip3 install django==5.0.0 pillow gunicorn --user --quiet
echo -e "${GREEN}✅ 依赖安装完成${NC}"

# 3. 创建项目目录
echo -e "${YELLOW}[3/8]${NC} 创建项目目录..."
mkdir -p ~/campus-forum
cd ~/campus-forum
echo "📁 工作目录: $(pwd)"

# 4. 复制项目文件（如果在同一目录）
if [ -f "/app/campus-forum/manage.py" ]; then
    echo "📦 从/app复制项目文件..."
    cp -r /app/campus-forum/* .
elif [ -f "$(dirname "$0")/manage.py" ]; then
    echo "📦 从脚本目录复制项目文件..."
    cp -r "$(dirname "$0")"/* .
else
    echo "⚠️  请确保在项目目录中运行此脚本"
fi

# 5. 数据库迁移
echo -e "${YELLOW}[4/8]${NC} 数据库迁移..."
python3 manage.py migrate --noinput
echo -e "${GREEN}✅ 数据库迁移完成${NC}"

# 6. 收集静态文件
echo -e "${YELLOW}[5/8]${NC} 收集静态文件..."
python3 manage.py collectstatic --noinput 2>/dev/null || echo "⚠️  静态文件收集跳过"
echo -e "${GREEN}✅ 静态文件收集完成${NC}"

# 7. 创建超级用户（可选）
echo -e "${YELLOW}[6/8]${NC} 是否创建管理员账号？(y/n)"
read -t 10 -n 1 create_superuser || create_superuser="n"
echo ""
if [ "$create_superuser" = "y" ]; then
    echo "请输入管理员信息："
    python3 manage.py createsuperuser
fi

# 8. 启动服务
echo -e "${YELLOW}[7/8]${NC} 准备启动服务..."
echo ""
echo -e "${GREEN}=========================================="
echo "✅ 部署完成！"
echo "==========================================${NC}"
echo ""
echo "📝 启动命令："
echo "   cd ~/campus-forum"
echo "   python3 manage.py runserver 0.0.0.0:8000"
echo ""
echo "🚀 或使用Gunicorn（生产环境）："
echo "   gunicorn campus_forum.wsgi:application --bind 0.0.0.0:8000"
echo ""
echo "🌐 访问地址："
echo "   http://<你的DevBox地址>:8000"
echo ""
echo -e "${YELLOW}是否现在启动服务？(y/n)${NC}"
read -t 10 -n 1 start_now || start_now="n"
echo ""
if [ "$start_now" = "y" ]; then
    echo "🚀 启动开发服务器..."
    python3 manage.py runserver 0.0.0.0:8000
else
    echo "💡 请手动执行上述启动命令"
fi
