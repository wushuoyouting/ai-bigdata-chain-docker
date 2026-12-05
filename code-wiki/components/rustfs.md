# RustFS

> **一句话结论**：RustFS 是 Apache 2.0 许可的 S3 兼容对象存储。本机单容器部署，与 MinIO 并存，不替换 MinIO 数据目录。

## 1. 定位

RustFS 只存对象。它不执行 SQL，不解析 Parquet，也不维护 Iceberg 表。

本仓用它验证 Apache 2.0 对象存储路线。存量 MinIO 继续承担湖仓链路。

| 项 | 取值 |
| --- | --- |
| 目录 | object-storage/rustfs/ |
| 镜像 | rustfs/rustfs:1.0.7 |
| 许可 | Apache 2.0 |
| 网络 | whd-net，固定 IP 172.30.0.22 |
| 服务名 | rustfs |
| S3 API | 容器内 9000，宿主 19000 |
| 控制台 | 容器内 9001，宿主 19001 |
| 数据卷 | volumes/data:/data，volumes/logs:/var/log/rustfs/ |
| 运行用户 | uid 10001 |

## 2. 启动

命令从仓库根目录执行。先加载凭据。

```bash
set -a
. object-storage/rustfs/.env
set +a
```

再建目录并修正属主。

```bash
mkdir -p object-storage/rustfs/volumes/data object-storage/rustfs/volumes/logs
docker run --rm \
  -v "$(pwd)/object-storage/rustfs/volumes:/fix" \
  alpine:3.20 \
  chown -R 10001:10001 /fix
```

启动容器。

```bash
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

| 参数 | 为什么这样写 |
| --- | --- |
| --ip 172.30.0.22 | 固定地址已登记；.5 至 .7 留给表格式逻辑占号 |
| 宿主 19000 / 19001 | 避开 MinIO 占用的 9000 / 9001 |
| chown 10001 | 容器以 uid 10001 写挂载目录 |
| RUSTFS_CONSOLE_ENABLE=true | 控制台与 S3 API 分端口运行 |

## 3. 验证

健康接口返回 200。

```bash
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:19000/health
```

同网络临时容器验证服务名互访。

```bash
docker run --rm --network whd-net --ip 172.30.0.100 alpine:3.20 \
  sh -c 'wget -q -S -O /dev/null http://rustfs:9000/health 2>&1 | head -1'
```

预期输出：HTTP/1.1 200 OK。

浏览器访问 http://localhost:19001。页面跳转到 /rustfs/console/auth/login/。用 .env 中的凭据密钥登录，进入桶列表页。

2026-12-04 实测项目：健康接口、控制台登录、服务名互访、mc 建桶与对象读写、MinIO 到 RustFS 的 mirror 复制。

## 4. 使用方式

mc 是主要客户端。别名指向宿主 S3 端口。

```bash
set -a
. object-storage/rustfs/.env
set +a
mc alias set rustfs http://localhost:${RUSTFS_API_PORT} \
  "$RUSTFS_ACCESS_KEY" "$RUSTFS_SECRET_KEY"
mc mb rustfs/lakehouse-rustfs
mc ls rustfs
```

Python 客户端使用 boto3 时显式开启 path-style。本段命令未实测。

```python
import boto3

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:19000",
    aws_access_key_id="<RUSTFS_AK>",
    aws_secret_access_key="<RUSTFS_SK>",
    config=boto3.session.Config(s3={"addressing_style": "path"}),
)

print([b["Name"] for b in s3.list_buckets()["Buckets"]])
```

代码中的凭据用占位符。真实值从 .env 读取，不写进脚本文件。

## 5. 与其他组件的关系

| 对象 | 关系 | 状态 |
| --- | --- | --- |
| MinIO | 并存，数据目录不共用；迁移走 S3 API | 已实测 copy |
| mc | 同一套命令，只换别名与 endpoint | 已实测 |
| Polaris | 需确认 endpoint 与 STS 凭证下发行为 | 未验证 |
| Doris / Flink / ClickHouse | 需确认 path-style 与凭据 | 未验证 |

桶策略、生命周期规则与身份配置不会随对象复制。迁移前目标桶须为空桶。

## 6. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | 挂载目录属主不匹配 | 用 alpine 对 volumes 执行 chown -R 10001:10001 |
| 容器创建报 IP 被占用 | 172.30.0.22 被临时容器占用 | 用 docker network inspect whd-net 找出并处理 |
| curl 访问 19001 返回 S3 XML | 控制台对非浏览器请求回落到 S3 | 用浏览器访问控制台 |
| 控制台无法登录 | 凭据与 .env 不一致 | 确认变量已加载后重建容器 |
| 其他容器无法访问 | 漏带网络或固定 IP | 重建时保留 --network whd-net 与 --ip 172.30.0.22 |
