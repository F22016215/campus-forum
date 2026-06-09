#!/bin/sh
# 迁移数据库
python manage.py migrate --noinput --run-syncdb

# 启动 Gunicorn
gunicorn campus_forum.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 60
