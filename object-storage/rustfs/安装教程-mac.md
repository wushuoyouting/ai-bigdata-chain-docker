# 安装教程

> 核对时点：2026-12-04 在 macOS 与 Docker Desktop 实测通过。
> 镜像 rustfs/rustfs:1.0.7 发布于 2026-11-26，为本仓固定基线。
> 安装前复核、安装步骤与启动验证命令均在本机执行通过。

本文给出 macOS 单节点安装流程。
读者完成本章后，可启动 RustFS 并验收容器、健康接口和控制台。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| RustFS | rustfs/rustfs:1.0.7 |
| 形态 | standalone，单节点单盘 |
| 固定 IP | 172.30.0.22 |
| S3 API 宿主端口 | 19000 |
| 控制台宿主端口 | 19001 |
| 共享网络 | whd-net |
| 内存下限 | 16G |

本教程不替换 MinIO 数据目录。
RustFS 与 MinIO 并存。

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

预期输出：ok。
不存在时执行下列命令。

```bash
docker network create --subnet 172.30.0.0/24 whd-net
```

③ 查询端口占用。

```bash
lsof -nP -iTCP:19000 -iTCP:19001 -sTCP:LISTEN
```

预期输出：无行。
存在输出时先处理占用进程。

④ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^rustfs$'
```

预期输出：无行。

⑤ 查 code-wiki 分配表取号。

打开 code-wiki/06-配置基线与例外.md 的 IP 分配表，核对 172.30.0.22 已登记给 RustFS。新组件从表内最大已登记号顺延取最小空号。取号后先登记 code-wiki 的 06、02、05 三张表，再执行安装命令。

不要用 docker network inspect 判断地址空闲。本机不会同时启动全部容器，未启动的容器不出现在输出里。按实时输出取号会撞已登记地址。

## 三、安装步骤

### 3.1 拉取镜像

```bash
docker pull rustfs/rustfs:1.0.7
```

预期输出：Status: Image is up to date 或 Downloaded newer image。

### 3.2 建目录

从项目根目录执行：

```bash
cd "$(git rev-parse --show-toplevel)"
mkdir -p object-storage/rustfs/volumes/data object-storage/rustfs/volumes/logs
```

预期输出：无报错。
目录下出现 data 与 logs 两个子目录。

### 3.3 写 .env

把 object-storage/rustfs/.env.example 复制为 object-storage/rustfs/.env。
两个占位符替换为自定义值。
不要使用默认值 rustfsadmin。

```bash
cp object-storage/rustfs/.env.example object-storage/rustfs/.env
chmod 600 object-storage/rustfs/.env
```

预期输出：无报错。
文件权限为 600。

### 3.4 调整目录属主

RustFS 官方镜像以非 root 用户 rustfs 运行，uid 与 gid 均为 10001。容器需要向挂载的 /data 与日志目录写文件。宿主目录属主不是 10001 时，容器写入报 Permission denied 并退出。因此绑定挂载目录的属主必须匹配 10001。

```bash
docker run --rm \
  -v "$(pwd)/object-storage/rustfs/volumes:/fix" \
  alpine:3.20 \
  chown -R 10001:10001 /fix
```

预期输出：无报错。
属主写入目录后持久生效。
重建容器不必重做本步。

### 3.5 启动容器

先加载凭据变量。

```bash
set -a
. object-storage/rustfs/.env
set +a
```

再启动容器。

```bash
docker rm -f rustfs

docker run -d \
  --name rustfs \
  --restart unless-stopped \
  --network whd-net \
  --ip 172.30.0.22 \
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

预期输出：容器 ID。
无端口冲突报错。

## 四、启动与验证

① 查看容器状态。

```bash
docker ps --filter name=rustfs --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
```

预期输出：rustfs 状态为 Up。
端口映射包含 19000 与 19001。

② 调用健康接口。

```bash
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:19000/health
```

预期输出：200。

③ 容器间服务名互访。

```bash
docker run --rm --network whd-net --ip 172.30.0.100 alpine:3.20 \
  sh -c 'wget -q -S -O /dev/null http://rustfs:9000/health 2>&1 | head -1'
```

预期输出：HTTP/1.1 200 OK。
失败时检查目标容器是否接入 whd-net。
.100 已被占用时顺延取号。

④ 打开控制台。
浏览器访问 http://localhost:19001。
页面跳转到 /rustfs/console/auth/login/。
用 .env 中的凭据选择密钥登录。

预期结果：控制台进入桶列表页。
控制台路径为 /rustfs/console/。

![00](../../images/object-storage/rustfs/00.png)

图 4-1：RustFS 控制台截图。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps 查 rustfs | 状态为 Up |
| 固定 IP | docker inspect rustfs | 地址为 172.30.0.22/24 |
| 网络接入 | docker inspect rustfs | Networks 包含 whd-net |
| 端口映射 | docker ps 查端口 | 19000 与 19001 均已映射 |
| 健康接口 | curl 访问 /health | 返回 200 |
| 服务名互访 | 临时容器 wget rustfs:9000 | 返回 HTTP 200 |
| 控制台登录 | 浏览器访问 19001 | 用配置凭据进入桶列表 |
| 凭据隔离 | 查看 .env 权限 | 权限为 600 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | 挂载目录属主不匹配 | 对 volumes 目录执行 chown -R 10001:10001 |
| 端口映射失败 | 19000 或 19001 被占用 | 处理占用进程或改用空闲宿主端口 |
| 容器创建报 IP 已被占用 | 172.30.0.22 与已启动容器冲突 | 按 code-wiki 分配表核对登记；冲突时先改表再重建，不按实时输出改号 |
| 健康接口超时 | 容器未就绪或端口写错 | 查看 docker logs rustfs |
| curl 访问 19001 返回 S3 XML 错误 | 控制台对非浏览器请求回落到 S3 应答 | 用浏览器访问控制台 |
| 控制台无法登录 | 凭据与 .env 不一致 | 确认变量已加载后重建容器 |
| 其他容器访问失败 | 未接入 whd-net | 重建时保留 --network whd-net 与 --ip 172.30.0.22 |
