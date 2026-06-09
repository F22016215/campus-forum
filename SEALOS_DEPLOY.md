# Sealos Cloud 部署指南

## 部署方式一：从 GitHub 一键部署（推荐）

### 步骤 1：将项目上传到 GitHub

1. 登录 [GitHub](https://github.com)
2. 创建新仓库 `campus-forum`
3. 在本地项目目录执行：
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/你的用户名/campus-forum.git
git push -u origin main
```

### 步骤 2：在 Sealos Cloud 部署

1. 登录 [Sealos Cloud](https://cloud.sealos.io)
2. 点击 **「应用管理」** → **「新建应用」**
3. 填写配置：
   - **镜像**：留空（使用源码构建）
   - **源码仓库**：`https://github.com/你的用户名/campus-forum`
   - **分支**：`main`
   - **构建命令**：`docker build -t campus-forum .`
   - **端口**：`8000`
   - **环境变量**：
     - `DEBUG=False`
   - **持久化存储**：
     - 挂载路径：`/app/db.sqlite3`
     - 容量：1GB

4. 点击 **「部署」** 等待构建完成

---

## 部署方式二：直接上传 Docker 镜像

### 步骤 1：本地构建镜像

```bash
# 在项目目录执行
docker build -t campus-forum:latest .

# 登录 Docker Hub 或 GHCR
docker login

# 推送镜像
docker tag campus-forum:latest yourusername/campus-forum:latest
docker push yourusername/campus-forum:latest
```

### 步骤 2：在 Sealos 部署

1. 镜像地址填：`docker.io/yourusername/campus-forum:latest`
2. 其他配置同上

---

## 部署后配置

### 初始化数据库

在 Sealos 终端执行：
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 访问应用

部署完成后，Sealos 会提供公网访问地址，格式如：
`https://campus-forum-xxxxx.sealos.site`

---

## 常见问题

**Q: 数据库数据会丢失吗？**
A: 不会，已配置持久化存储，SQLite 数据库会持久保存。

**Q: 如何更新部署？**
A: 更新 GitHub 代码后，在 Sealos 点击「重新部署」即可。

**Q: 如何查看日志？**
A: 在 Sealos 应用详情页点击「日志」查看。
