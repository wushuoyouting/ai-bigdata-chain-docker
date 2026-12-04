# MinIO

## 1. 定位

S3 兼容对象存储，是湖仓链路的**数据起点**与**湖表落点**：存放 ODS 原始文件、Paimon warehouse，供 Doris S3 Load、Flink Paimon、mc 等访问。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | minio/ |
| 部署 | 单条 docker run，**不用 Compose** |
| 镜像 | minio/minio:RELEASE.2025-02-07T23-21-09Z |
| mc 镜像 | minio/mc:RELEASE.2025-08-13T08-35-41Z |
| 平台 | linux/amd64（本机 arm64 需 --platform linux/amd64，E-06） |
| 网络 | whd-net，别名 minio，固定 IP 172.30.0.3 |
| 端口 | 9000 S3 API / 9001 Console |
| 数据卷 | minio/data:/data |

## 3. 启动

```bash
mkdir -p /Users/wenhuadong/docker/object-storage/minio/data
set -a; . /Users/wenhuadong/docker/object-storage/minio/.env; set +a

docker run -d \
  --name minio \
  --network whd-net --network-alias minio \
  --ip 172.30.0.3 \
  --platform linux/amd64 \
  -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER="$MINIO_AK" \
  -e MINIO_ROOT_PASSWORD="$MINIO_SK" \
  -v /Users/wenhuadong/docker/object-storage/minio/data:/data \
  "minio/minio:$MINIO_TAG" \
  server /data --console-address ":9001"
```

| 参数 | 说明 |
| --- | --- |
| --network-alias minio | 容器内统一写 http://minio:9000 |
| -p 9000 | S3 API，Doris / Flink / mc 全走这个 |
| -p 9001 | Console，仅浏览器管理 |
| --console-address ":9001" | 不写会让 Console 随机端口，映射失效 |
| MINIO_ROOT_USER/PASSWORD | ≥8 位，不用默认值，真值在 .env |
| -v .../data:/data | 删容器不丢数据 |

## 4. 初始化

安装阶段**不建桶、不建前缀、不上传文件、不建 access key**。交付时 minio/data 应仅有 .minio.sys。

项目阶段示例（仅作约定，不在安装阶段执行）：

| 约定 | 值 |
| --- | --- |
| 桶 | lakehouse |
| 前缀 | ods/user_profile/、ods/user_event/、paimon/ |
| S3 Load endpoint | http://minio:9000 |
| Paimon warehouse | s3://lakehouse/paimon |

## 5. 验证

```bash
# 本机 health
curl -fsS http://localhost:9000/minio/health/live -o /dev/null -w '%{http_code}\n'   # 200

# Console
curl -fsS -o /dev/null -w '%{http_code}\n' http://localhost:9001                      # 200

# 同网络 DNS + 端口
docker run --rm --network whd-net busybox:1.36 \
  sh -c 'nslookup minio && nc -zv minio 9000'

# 必做：从 Doris BE 容器验证（S3 Load 实际下载方）
docker exec doris-be sh -c \
  'getent hosts minio && wget -qO- http://minio:9000/minio/health/live && echo OK'
```

## 6. 使用方式

| 方式 | 适用 |
| --- | --- |
| Console localhost:9001 | 浏览器日常管理、建桶、看对象 |
| mc 命令行 | 最推荐；批量上传、同步、策略 |
| AWS CLI / boto3 / s3cmd / rclone | 通用 S3 客户端 |
| 预签名 URL + curl | 临时下载 / 上传 |

三条铁律：

1. 9000 是 S3 API，9001 是 Console，不能混；
2. 容器内 endpoint 用 http://minio:9000，不是 localhost；
3. Doris **S3 Load** 的 path-style 属性是 use_path_style，Paimon 是 s3.path-style-access（连字符）。

## 7. 与其他组件的关系

| 调用方 | 地址 | 用途 |
| --- | --- | --- |
| Doris BE | http://minio:9000 | S3 Load 下载 |
| Doris FE | http://minio:9000 | Paimon Catalog 元数据 |
| Flink JM/TM | http://minio:9000 | Paimon warehouse 读写 |
| mc / 本机 | http://localhost:9000 | 管理 |

## 8. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| S3 Load Connection refused / UnknownHost: minio | BE 未接入网络或 endpoint 写了 localhost | 改 http://minio:9000 |
| 本机 curl 通、导入失败 | 下载方是 BE | 做 BE 侧验证 |
| 把 9001 写进 s3.endpoint | Console 口不是 API | 改 9000 |
| AccessDenied / SignatureDoesNotMatch | AK/SK 错、特殊字符未转义、时间差大 | 核对凭据与时间 |
| 签名不匹配且密钥没错 | 走了 virtual-host 风格 | 开 path-style |
| bucket does not exist | 桶名/前缀写错 | mc ls 核对 |
| 容器起不来 | 口令少于 8 位 | 换 ≥8 位 |
| 挂载卷后反复重启 | 权限 / 磁盘满 | 看日志、df -h |
| 删容器后数据还在 | 数据卷未删 | 只有 rm -rf minio/data/* 才清 |
| 表头被当脏数据 | CSV 带表头 | 造数默认不带表头 |
