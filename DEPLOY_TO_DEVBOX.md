# 🚀 部署到 DevBox 完整指南

## 方法一：一键上传部署（推荐）

### 步骤1：在VSCode中上传文件
1. 在VSCode左侧文件浏览器，找到DevBox连接
2. 右键点击目录（如 `/app` 或 `~/`)
3. 选择「上传文件」→ 选择 `campus-forum-deploy.zip`

### 步骤2：在VSCode终端（DevBox）执行
```bash
# 解压项目
cd ~/
unzip campus-forum-deploy.zip -d campus-forum
cd campus-forum

# 安装依赖
pip3 install django==5.0.0 pillow gunicorn --user

# 数据库迁移
python3 manage.py migrate

# 启动服务
python3 manage.py runserver 0.0.0.0:8000
```

---

## 方法二：直接创建文件（无需上传ZIP）

在VSCode终端（DevBox）中**逐条执行**以下命令：

### 1. 创建项目结构
```bash
mkdir -p ~/campus-forum/{forum,templates/forum,static/css,static/js,media/avatars,staticfiles}
cd ~/campus-forum
```

### 2. 创建Django项目
```bash
django-admin startproject campus_forum .
python3 manage.py startapp forum
```

### 3. 安装依赖
```bash
pip3 install django==5.0.0 pillow gunicorn --user
```

### 4. 配置文件（我会在VSCode中帮你创建）

---

## 🌐 访问地址

DevBox启动后会显示访问地址，通常为：
- `https://<devbox-id>.devbox.sealos.io`
- 或在Sealos DevBox管理界面查看「访问地址」

---

## ⚠️ 保持运行

要让项目持续运行半个月，需要：
1. 使用 `nohup` 或 `screen` 保持进程
2. 或使用Gunicorn + systemd服务

```bash
# 使用nohup后台运行
nohup python3 manage.py runserver 0.0.0.0:8000 > server.log 2>&1 &

# 查看日志
tail -f server.log
```

---

## 📞 需要帮助？

告诉我你执行到哪一步遇到问题，我会帮你解决！
