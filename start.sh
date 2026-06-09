#!/bin/bash
echo "🚀 启动校园论坛..."

# 进入项目目录
cd /app/campus-forum

# 安装依赖
pip3 install -r requirements.txt gunicorn

# 数据库迁移
python3 manage.py migrate

# 收集静态文件
python3 manage.py collectstatic --noinput

# 启动Gunicorn
gunicorn campus_forum.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --timeout 60 \
    --access-logfile - \
    --error-logfile -
