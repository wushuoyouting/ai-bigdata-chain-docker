# 安装教程

> **本文为草案**：命令按 RustFS 官方文档与仓库约定整理，尚未实测，也未在本机执行。Docker 守护进程恢复后再实测回填结果。

本文是 macOS 与 Docker Desktop 的 RustFS 单节点安装流程。形态为一个容器，接入 whd-net。API 宿主端口为 19000，控制台为 19001。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| RustFS | rustfs/rustfs:1.0.7 |
| 形态 | standalone，单节点单盘 |
| S3 API 宿主端口 | 19000 |
| 控制台宿主端口 | 19001 |
| 共享网络 | whd-net |
| 内存下限 | 16G |

本教程不替换 MinIO 数据目录。RustFS 与 MinIO 并存。

## 二、安装前复核

① 确认 Docker 守护进程运行。

```bash
docker ps >/dev/null 2>&1 && echo ok
```

预期输出：ok。

② 确认 whd-net 存在。

```bash
docker network inspect whd-net >/dev/null 2>&1 && echo ok
```

预期输出：ok。不存在时按项目根目录 README 的命令创建。

③ 查询端口占用。

```bash
lsof -nP -iTCP:19000 -iTCP:19001 -sTCP:LISTEN
```

预期输出：无行。存在输出时先处理占用进程。

④ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^rustfs$'
```

预期输出：无行。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p object-storage/rustfs/volumes/data object-storage/rustfs/volumes/logs
```

预期输出：无报错。目录下出现 data 与 logs 两个子目录。

### 3.2 写 .env

把 object-storage/rustfs/.env.example 复制为 object-storage/rustfs/.env。两个占位符替换为自定义值。不要使用默认值 rustfsadmin。

```bash
cp object-storage/rustfs/.env.example object-storage/rustfs/.env
chmod 600 object-storage/rustfs/.env
```

预期输出：无报错。文件权限为 600。

### 3.3 调整目录属主

RustFS 容器以用户 10001 运行。绑定挂载目录需匹配该用户。

```bash
docker run --rm \
  -v "$(pwd)/object-storage/rustfs/volumes:/fix" \
  alpine:3.20 \
  chown -R 10001:10001 /fix
```

预期输出：无报错。

### 3.4 启动容器

先加载凭据变量。

```bash
set -a
. object-storage/rustfs/.env
set +a
```

再启动容器。

```bash
docker run -d \
  --name rustfs \
  --restart unless-stopped \
  --network whd-net \
  -p "${RUSTFS_API_PORT}:9000" \
  -p "${RUSTFS_CONSOLE_PORT}:9001" \
  -v "$(pwd)/object-storage/rustfs/volumes/data:/data" \
  -v "$(pwd)/object-storage/rustfs/volumes/logs:/var/log/rustfs/" \
  -e RUSTFS_ACCESS_KEY="$RUSTFS_ACCESS_KEY" \
  -e RUSTFS_SECRET_KEY="$RUSTFS_SECRET_KEY" \
  -e RUSTFS_ADDRESS=":9000" \
  -e RUSTFS_CONSOLE_ADDRESS=":9001" \
  -e RUSTFS_CONSOLE_ENABLE=true \
  -e RUSTFS_OBS_LOGGER_LEVEL=error \
  -e RUSTFS_OBS_LOG_DIRECTORY="/var/log/rustfs/" \
  rustfs/rustfs:${RUSTFS_TAG} \
  /data
```

预期输出：容器 ID。无端口冲突报错。

## 四、启动与验证

① 查看容器状态。

```bash
docker ps --filter name=rustfs --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
```

预期输出：rustfs 状态为 Up，端口映射包含 19000 与 19001。

② 调用健康接口。

```bash
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:19000/health
```

预期输出：200。

③ 打开控制台。浏览器访问 http://localhost:19001，用 .env 中的凭据登录。

预期结果：控制台进入桶列表页。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps 查 rustfs | 状态为 Up |
| 网络接入 | docker inspect rustfs | Networks 包含 whd-net |
| 端口映射 | docker ps 查端口 | 19000 与 19001 均已映射 |
| 健康接口 | curl 访问 /health | 返回 200 |
| 控制台登录 | 浏览器访问 19001 | 可用配置凭据登录 |
| 凭据隔离 | 查看 .env 权限 | 权限为 600 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | 挂载目录属主不匹配 | 重做 3.3 的 chown 步骤 |
| 端口映射失败 | 19000 或 19001 被占用 | 处理占用进程或改用空闲宿主端口 |
| 健康接口超时 | 容器未就绪或端口写错 | 查看 docker logs rustfs |
| 控制台无法登录 | 凭据与 .env 不一致 | 确认变量已加载后重建容器 |
| 其他容器访问失败 | 未接入 whd-net | 重建时保留 --network whd-net |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
