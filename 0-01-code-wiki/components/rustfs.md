# RustFS

## 1. 定位

RustFS 是 Apache 2.0 许可的 S3 兼容对象存储。
本机用单容器部署。
RustFS 与 MinIO 并存。
两者不共用数据目录。

## 2. 文档结构

1-02-object-storage/rustfs/ 使用统一四册。

| 文档 | 一级标题 | 职责 |
| --- | --- | --- |
| README.md | RustFS 对象存储 | 定位、版本基线、端点、目录与文档入口 |
| 基本原理.md | 基本原理 | 服务模型、S3 兼容范围与边界 |
| 安装教程-mac.md | 安装教程 | 目录属主、容器安装与验收 |
| 基本使用.md | 基本使用 | 入口、脚本、Web、组件接入与对象操作 |

基本使用按七章组织。

| 章 | 内容 |
| --- | --- |
| 一 | 入口与凭据 |
| 二 | 脚本连接 |
| 三 | Web 端连接 |
| 四 | 组件接入 |
| 五 | 对象操作 |
| 六 | 迁移备份 |
| 七 | 操作验收 |

截图目录为 0-03-images/object-storage/rustfs/。

## 3. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | 1-02-object-storage/rustfs/ |
| 服务名 | rustfs |
| 固定 IP | 172.30.0.22 |
| 容器 S3 endpoint | http://rustfs:9000 |
| 宿主 S3 endpoint | http://localhost:19000 |
| 控制台 | http://localhost:19001 |
| 容器控制台 | http://rustfs:9001 |
| 镜像 | rustfs/rustfs:1.0.7 |
| 运行用户 | uid 10001 |
| 数据目录 | 1-02-object-storage/rustfs/volumes |

宿主端口避开 MinIO 的 9000 与 9001。
容器内端口保持官方默认。
curl 访问 19001 会回落到 S3 响应。
控制台要用浏览器访问。

## 4. 启动

命令从仓库根目录执行。
先加载凭据。

```bash
set -a
. 1-02-object-storage/rustfs/.env
set +a
```

再建目录并修正属主。

```bash
mkdir -p 1-02-object-storage/rustfs/volumes/data 1-02-object-storage/rustfs/volumes/logs
docker run --rm \
  -v "$(pwd)/1-02-object-storage/rustfs/volumes:/fix" \
  alpine:3.20 \
  chown -R 10001:10001 /fix
```

再启动容器。

```bash
docker run -d \
  --name rustfs \
  --restart unless-stopped \
  --network whd-net \
  --ip 172.30.0.22 \
  -p "${RUSTFS_API_PORT}:9000" \
  -p "${RUSTFS_CONSOLE_PORT}:9001" \
  -v "$(pwd)/1-02-object-storage/rustfs/volumes/data:/data" \
  -v "$(pwd)/1-02-object-storage/rustfs/volumes/logs:/var/log/rustfs/" \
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
| --ip 172.30.0.22 | 固定地址已登记 |
| 宿主 19000 / 19001 | 避开 MinIO |
| chown 10001 | 容器以 uid 10001 写目录 |
| RUSTFS_CONSOLE_ENABLE | S3 API 与控制台分端口 |

## 5. 验证

```bash
curl -sS -o /dev/null -w '%{http_code}\n' \
  http://localhost:19000/health

docker run --rm --network whd-net --ip 172.30.0.100 alpine:3.20 \
  sh -c 'wget -q -S -O /dev/null http://rustfs:9000/health 2>&1 | head -1'
```

| 检查 | 通过判据 |
| --- | --- |
| 健康接口 | 返回 200 |
| 服务名互访 | 返回 HTTP/1.1 200 OK |
| 控制台 | 浏览器打开 19001 并可登录 |
| 对象读写 | mc 建桶、上传与回读成功 |

凭据真值从 1-02-object-storage/rustfs/.env 读取。
文档正文只保留占位符。

## 6. 使用方式

mc 是主要客户端。
别名指向宿主 S3 端口。

```bash
set -a
. 1-02-object-storage/rustfs/.env
set +a
mc alias set rustfs http://localhost:${RUSTFS_API_PORT} \
  "$RUSTFS_ACCESS_KEY" "$RUSTFS_SECRET_KEY"
mc mb rustfs/lakehouse-rustfs
mc ls rustfs
```

Python 客户端使用 boto3 时显式开启 path-style。
本段代码未实测。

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

代码中的 AK 与 SK 用占位符。
真实值从 .env 读取。

## 7. S3 参数口径

| 场景 | 凭据属性 | path-style 属性 | 本次状态 |
| --- | --- | --- | --- |
| Doris S3 Load | s3.access_key / s3.secret_key | use_path_style = "true" | 未验证 |
| Doris Paimon Catalog | s3.access_key / s3.secret_key | s3.path-style-access = "true" | 未验证 |
| Flink Paimon | s3.access-key / s3.secret-key | s3.path.style.access = 'true' | 未验证 |
| Iceberg | 按 catalog 配置 | s3.path-style-access = "true" | 未验证 |

属性名不要互换。
手动验证命令本次未执行。
表格式接入状态记为未验证。

## 8. 与其他组件的关系

| 对象 | 关系 | 状态 |
| --- | --- | --- |
| MinIO | 并存，数据目录不共用 | 已实测 copy |
| mc | 同一套命令，只换别名与 endpoint | 已实测 |
| Polaris | STS 与凭证下发行为待确认 | 未验证 |
| Doris / Flink | 需确认 path-style 与凭据 | 未验证 |
| Paimon / Iceberg | 手动验证命令未执行 | 未验证 |

桶策略、生命周期规则与身份配置不会随对象复制。
迁移前目标桶须为空桶。

## 9. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | 挂载目录属主不匹配 | 执行 chown -R 10001:10001 |
| 容器创建报 IP 被占用 | 172.30.0.22 被临时容器占用 | 用 docker network inspect 查占用 |
| curl 访问 19001 返回 S3 XML | 控制台对非浏览器请求回落 S3 | 用浏览器访问控制台 |
| 控制台无法登录 | 凭据与 .env 不一致 | 确认变量已加载后重建容器 |
| 其他容器无法访问 | 漏带网络或固定 IP | 保留 --network 与 --ip 参数 |
| path-style 报错 | 属性名按场景不同 | 按 S3 参数口径表修改 |
