# Garage 安装教程

> **核对时点**：2026-12-05 在 macOS 与 Docker Desktop 实测通过。镜像 dxflrs/garage:v2.6.0 发布于 2026-11-25，为本仓固定基线。镜像为 arm64 原生，无需指定平台。

本文是 macOS 与 Docker Desktop 的 Garage 单节点安装流程。形态为一个容器以 single-node 模式启动，接入 whd-net。S3 API 宿主端口为 19390，管理界面为 19393。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| Garage | dxflrs/garage:v2.6.0 |
| 形态 | single-node，单节点单盘 |
| 固定 IP | 172.30.0.24 |
| S3 API 宿主端口 | 19390 |
| 管理界面宿主端口 | 19393 |
| 共享网络 | whd-net |
| 内存下限 | 16G |

本教程不替换 MinIO 与 RustFS 的数据目录。Garage 与两者并存。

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
lsof -nP -iTCP:19390 -iTCP:19393 -sTCP:LISTEN
```

预期输出：无行。存在输出时先处理占用进程。宿主端口只改 -p 左侧，容器内端口保持官方默认。下表为本次映射。

| 服务 | 容器内端口 | 宿主端口 | 避让说明 |
| --- | --- | --- | --- |
| S3 API | 3900 | 19390 | 避开 MinIO 9000、RustFS 19000、SeaweedFS 18330 |
| Admin API 与 Web 管理界面 | 3903 | 19393 | 同上 |
| 节点间 RPC | 3901 | 不映射 | 单节点自通，宿主无需访问 |
| 静态网站 | 3902 | 不启用 | 本仓不使用网站托管 |

④ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^garage$'
```

预期输出：无行。

⑤ 查询固定 IP 占用。

```bash
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

预期输出：无行包含 172.30.0.24。下表为 code-wiki 登记的 whd-net 分配基线。Garage 按新常驻组件规则顺延取号。

| 地址 | 用途 | 类型 |
| --- | --- | --- |
| 172.30.0.1 | 网关 | Docker |
| .2 | DolphinScheduler | 静态 |
| .3 | MinIO | 静态 |
| .4 | Iceberg / Polaris | 静态 |
| .5 / .6 / .7 | Paimon / Hudi / Delta | 逻辑占号，不启容器 |
| .8 / .9 | Doris FE / BE | 静态 |
| .10 | StarRocks | 静态 |
| .11 | Kafka | 静态 |
| .12 | Kafbat UI | 静态 |
| .13 | Fluss | 静态 |
| .14 | Flink | 静态 |
| .16 | Dinky | 静态 |
| .17 | Superset | 静态 |
| .18 | Mineru | 静态 |
| .19 | SeaTunnel | 静态 |
| .20 | ClickHouse | 静态 |
| .21 | Spark | 静态 |
| .22 | RustFS | 静态 |
| .23 | SeaweedFS | 静态 |
| .24 | Garage | 静态，本组件 |
| .25 ~ .99 | 新常驻组件预留 | 登记后顺延取号 |
| .100 ~ .199 | 临时 / 调试容器 | 显式取号，随用随删 |
| .200 ~ .219 | 有状态组件预留 | 登记后使用 |
| .220 ~ .239 | 数据库 / 元数据库预留 | 登记后使用 |
| .240 ~ .254 | 保留不分配 | 不使用 |

Milvus 的 standalone 与 etcd 是动态分配例外，依赖别名互访。临时容器显式指定 .100 ~ .199 段地址，随用随删。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
cd "$(git rev-parse --show-toplevel)"
mkdir -p object-storage/garage/conf object-storage/garage/data
```

预期输出：无报错。目录下出现 conf 与 data 两个子目录。

### 3.2 写 .env

生成四项密钥并写入 object-storage/garage/.env。四项密钥均由命令现场生成，不使用示例值。

```bash
RPC=$(openssl rand -hex 32)
TOKEN=$(openssl rand -base64 32)
AK="GK$(openssl rand -hex 14)"
SK=$(openssl rand -hex 32)

cat > object-storage/garage/.env <<EOF
GARAGE_TAG=v2.6.0
GARAGE_S3_PORT=19390
GARAGE_ADMIN_PORT=19393
GARAGE_RPC_SECRET=$RPC
GARAGE_ADMIN_TOKEN=$TOKEN
GARAGE_DEFAULT_BUCKET=lakehouse-garage
GARAGE_DEFAULT_ACCESS_KEY=$AK
GARAGE_DEFAULT_SECRET_KEY=$SK
EOF

chmod 600 object-storage/garage/.env
```

预期输出：无报错。文件权限为 600。

| 变量 | 用途 |
| --- | --- |
| GARAGE_TAG | 镜像 tag |
| GARAGE_S3_PORT / GARAGE_ADMIN_PORT | 宿主端口 |
| GARAGE_RPC_SECRET | 节点间 RPC 共享密钥 |
| GARAGE_ADMIN_TOKEN | 管理 API 与 Web 界面登录令牌 |
| GARAGE_DEFAULT_BUCKET | 启动时自动创建的桶名 |
| GARAGE_DEFAULT_ACCESS_KEY / GARAGE_DEFAULT_SECRET_KEY | 启动时自动创建的 S3 密钥对 |

### 3.3 写 garage.toml

```bash
cat > object-storage/garage/conf/garage.toml <<'EOF'
metadata_dir = "/var/lib/garage/meta"
data_dir = "/var/lib/garage/data"
db_engine = "lmdb"
replication_factor = 1
rpc_bind_addr = "[::]:3901"

[s3_api]
s3_region = "garage"
api_bind_addr = "[::]:3900"

[admin]
api_bind_addr = "[::]:3903"
EOF
```

预期输出：无报错。文件内容与上文完全一致。

replication_factor 单节点必须为 1。v2 已删除 replication_mode 参数，写旧参数会拒绝启动。密钥不写入本文件，全部经环境变量注入。

### 3.4 启动容器

先加载凭据变量。

```bash
set -a
. object-storage/garage/.env
set +a
```

再启动容器。

```bash
docker rm -f garage

docker run -d \
  --name garage \
  --restart unless-stopped \
  --network whd-net \
  --network-alias garage \
  --ip 172.30.0.24 \
  -p "${GARAGE_S3_PORT}:3900" \
  -p "${GARAGE_ADMIN_PORT}:3903" \
  -v "$(pwd)/object-storage/garage/conf/garage.toml:/etc/garage.toml:ro" \
  -v "$(pwd)/object-storage/garage/data:/var/lib/garage" \
  -e GARAGE_RPC_SECRET="$GARAGE_RPC_SECRET" \
  -e GARAGE_ADMIN_TOKEN="$GARAGE_ADMIN_TOKEN" \
  -e GARAGE_DEFAULT_BUCKET="$GARAGE_DEFAULT_BUCKET" \
  -e GARAGE_DEFAULT_ACCESS_KEY="$GARAGE_DEFAULT_ACCESS_KEY" \
  -e GARAGE_DEFAULT_SECRET_KEY="$GARAGE_DEFAULT_SECRET_KEY" \
  dxflrs/garage:${GARAGE_TAG} \
  /garage server --single-node --default-bucket
```

预期输出：容器 ID。无端口冲突报错。

single-node 模式自动完成集群初始化：分配 zone dc1、写入 layout、启动后台任务。default-bucket 模式自动创建 .env 中的桶与密钥对，密钥为桶 owner。不需要手工执行 layout assign 与 layout apply。

镜像基于 scratch 构建，容器内没有 shell。所有命令行操作都通过 docker exec garage /garage 调用。

## 四、启动与验证

① 查看容器状态。

```bash
docker ps --filter name=garage --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
```

预期输出：garage 状态为 Up，端口映射包含 19390 与 19393。

② 调用健康接口。

```bash
curl -sS http://localhost:19393/health
```

预期输出：Garage is fully operational，HTTP 状态 200。健康接口无需令牌。

③ 查看节点状态。

```bash
docker exec garage /garage status
```

预期输出：HEALTHY NODES 表包含一行，Zone 为 dc1，Capacity 显示本机磁盘容量，Version 为 v2.6.0。

④ 核对默认桶与密钥。

```bash
docker exec garage /garage bucket list
docker exec garage /garage key list
```

预期输出：桶列表包含 lakehouse-garage。密钥列表包含 default access key，ID 以 GK 开头。

⑤ 容器间服务名互访。

```bash
docker run --rm --network whd-net --ip 172.30.0.100 alpine:3.20 \
  sh -c 'wget -q -O - http://garage:3903/health'
```

预期输出：Garage is fully operational。失败时检查目标容器是否接入 whd-net。.100 已被占用时顺延取号。

⑥ 打开 Web 管理界面。浏览器访问 http://localhost:19393，页面重定向到 /ui/。登录框填两项：API Endpoint 填 http://localhost:19393，Admin Token 填 .env 中 GARAGE_ADMIN_TOKEN 的值。

预期结果：进入集群总览页，显示节点、桶、密钥与管理令牌四类卡片。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps 查 garage | 状态为 Up |
| 固定 IP | docker inspect garage | 地址为 172.30.0.24/24 |
| 网络接入 | docker inspect garage | Networks 包含 whd-net |
| 端口映射 | docker ps 查端口 | 19390 与 19393 均已映射 |
| 健康接口 | curl 访问 /health | 返回 200 |
| 节点状态 | docker exec garage /garage status | 节点 HEALTHY，Zone 为 dc1 |
| 默认桶 | docker exec garage /garage bucket list | 包含 lakehouse-garage |
| 默认密钥 | docker exec garage /garage key list | 包含 GK 开头的密钥 |
| 服务名互访 | 临时容器 wget garage:3903 | 返回 fully operational |
| 管理界面 | 浏览器访问 19393 | 输入令牌后进入集群总览 |
| 凭据隔离 | 查看 .env 权限 | 权限为 600 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | garage.toml 写了 replication_mode 等 v2 已删除参数 | 删除旧参数，改用 replication_factor |
| 启动报 Refusing to run in single-node mode | data 目录中已存在 layout | 去掉 --single-node 参数，直接启动 |
| 端口映射失败 | 19390 或 19393 被占用 | 处理占用进程或改用空闲宿主端口 |
| 容器创建报 IP 已被占用 | 172.30.0.24 被其他容器动态占用 | 用 docker network inspect whd-net 找出占用容器并处理 |
| 健康接口返回 503 | 节点未就绪或 quorum 不满足 | 查看 docker logs garage，等待就绪后重试 |
| 管理界面登录失败 | 令牌与 .env 不一致 | 确认 GARAGE_ADMIN_TOKEN 已加载后重建容器 |
| 客户端报 AuthorizationHeaderMalformed | 请求 region 与 s3_region 不一致 | 客户端 region 写 garage；mc 自动重试，aws 与 boto3 需显式指定 |
| 其他容器访问失败 | 未接入 whd-net | 重建时保留 --network whd-net 与 --ip 172.30.0.24 |

2026-12-05 实测记录：第二章各复核命令、第三章安装命令、第四章验证命令在本机全部执行通过。
