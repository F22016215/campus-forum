#!/usr/bin/env bash
# Render.com 构建脚本

set -o errexit  # 遇到错误退出

echo "🚀 开始构建校园论坛..."

# 安装依赖
pip install -r requirements.txt

# 收集静态文件
python manage.py collectstatic --noinput

# 数据库迁移
python manage.py migrate

echo "✅ 构建完成！"
