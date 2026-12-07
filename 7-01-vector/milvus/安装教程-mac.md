# 安装教程

本文是 macOS 与 Docker Desktop 的 Milvus standalone 安装流程。形态为 milvus 加 etcd 两个容器，对象存储复用既有 minio 容器。内存下限 16G。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| Milvus | milvusdb/milvus:v3.0.5，standalone |
| etcd | quay.io/coreos/etcd:v3.5.14 |
| 对象存储 | 复用 object-storage 的 minio 容器 |
| 内存下限 | 16G |

## 二、安装前复核

① 确认 Docker 守护进程运行。

```bash
docker ps >/dev/null 2>&1 && echo ok
```

预期输出：ok。

② 确认 minio 容器存在且接入 whd-net。

```bash
docker ps -a --format '{{.Names}}\t{{.Networks}}' | grep '^minio'
```

预期输出：minio 后接 whd-net。状态为 Exited 时先执行 docker start minio。

③ 查询端口占用。三个端口为 19530、9091、8000。

```bash
lsof -nP -iTCP:19530 -iTCP:9091 -iTCP:8000 -sTCP:LISTEN
```

预期输出：无任何行，表示端口空闲。有输出时改用空闲端口，同步修改本文命令与基线表。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 7-01-vector/milvus/volumes/etcd 7-01-vector/milvus/volumes/milvus
```

预期输出：无报错。7-01-vector/milvus/volumes 下出现 etcd 与 milvus 两个目录。

### 3.2 写 .env

口令占位符替换方法：MINIO_AK 与 MINIO_SK 的真值与 1-02-object-storage/minio/.env 中同名变量一致。写入后执行 chmod 600 7-01-vector/milvus/.env。

```bash
cat > 7-01-vector/milvus/.env <<'EOF'
MILVUS_TAG=v3.0.5
ETCD_TAG=v3.5.14
ATTU_TAG=v2.6.4
MINIO_BUCKET=milvus
MINIO_ROOT_PATH=milvus
MINIO_AK=<MINIO_AK>
MINIO_SK=<MINIO_SK>
EOF
chmod 600 7-01-vector/milvus/.env
```

### 3.3 写编排文件

```bash
cat > 7-01-vector/milvus/docker-compose.whd.yml <<'EOF'
services:
  milvus-etcd:
    image: quay.io/coreos/etcd:v3.5.14
    container_name: milvus-etcd
    restart: unless-stopped
    environment:
      - ETCD_AUTO_COMPACTION_MODE=revision
      - ETCD_AUTO_COMPACTION_RETENTION=1000
      - ETCD_QUOTA_BACKEND_BYTES=4294967296
      - ETCD_SNAPSHOT_COUNT=50000
    volumes:
      - ./volumes/etcd:/etcd
    command: etcd -advertise-client-urls=http://milvus-etcd:2379 -listen-client-urls http://0.0.0.0:2379 --data-dir /etcd
    networks:
      - whd-net

  milvus-standalone:
    image: milvusdb/milvus:v3.0.5
    container_name: milvus-standalone
    restart: unless-stopped
    command: ["milvus", "run", "standalone"]
    environment:
      ETCD_ENDPOINTS: milvus-etcd:2379
      MINIO_ADDRESS: minio:9000
      MINIO_ACCESS_KEY_ID: ${MINIO_AK}
      MINIO_SECRET_ACCESS_KEY: ${MINIO_SK}
      MINIO_BUCKET_NAME: ${MINIO_BUCKET}
      MINIO_ROOT_PATH: ${MINIO_ROOT_PATH}
    volumes:
      - ./volumes/milvus:/var/lib/milvus
    ports:
      - "19530:19530"
      - "9091:9091"
    depends_on:
      - milvus-etcd
    networks:
      - whd-net

networks:
  whd-net:
    external: true
EOF
```

MINIO_ADDRESS 的值 minio:9000 指向既有 minio 容器。两个容器都不设内置 MinIO。

### 3.4 创建专用桶

先加载口令变量，再在 minio 容器内建桶：

```bash
source 7-01-vector/milvus/.env
docker exec minio mc alias set local http://127.0.0.1:9000 "$MINIO_AK" "$MINIO_SK"
docker exec minio mc mb local/milvus --ignore-existing
```

预期输出：Bucket created successfully local/milvus。桶已存在时 --ignore-existing 静默通过。

## 四、启动与验证

从项目根目录执行：

```bash
docker compose -f 7-01-vector/milvus/docker-compose.whd.yml up -d
```

预期输出：milvus-etcd Started 与 milvus-standalone Started 两行。

等待约 15 秒后验证健康状态：

```bash
curl -s -m 5 http://127.0.0.1:9091/healthz
```

预期输出：OK。

验证业务接口：

```bash
curl -s -m 5 http://127.0.0.1:19530/v2/vectordb/collections/list \
  -H 'Content-Type: application/json' -d '{"dbName":"default"}'
```

预期输出：{"code":0,"data":[]}。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps --filter name=milvus --format '{{.Names}}\t{{.Status}}' | 两行输出均为 Up 开头 |
| 健康检查 | curl http://127.0.0.1:9091/healthz | 返回 OK |
| 业务接口 | curl http://127.0.0.1:19530/v2/vectordb/collections/list | code 为 0 |
| 端到端检索 | 基本使用.md 的检索命令 | 返回 code 0 与结果数组 |
| 数据落盘 | docker exec minio mc ls --recursive local/milvus | 出现 insert_log 对象，执行 flush 后可见 |
| 排除生效 | git status --short 7-01-vector/ | volumes 目录不出现在输出中 |

## 六、故障速查

| 现象 | 原因与处理 |
| --- | --- |
| milvus-standalone 反复重启 | docker logs milvus-standalone 查 MinIO 连接报错。多数是 minio 容器未运行，执行 docker start minio 后重启编排 |
| 日志报桶不存在 | 执行 3.4 的建桶命令后重启编排 |
| 日志报 AccessDenied | .env 中 MINIO_AK 与 MINIO_SK 与 minio 容器口令不一致，核对后重写 .env |
| 端口映射失败 | 19530 或 9091 被占用，按安装前复核换端口，同步改编排文件 |
| REST 请求返回 404 | 请求发到了 9091。v3.0.5 的 RESTful v2 只在 19530 端口 |
| curl 19530 连接被拒 | 容器未启动完成，等待 30 秒重试，或 docker logs 查启动报错 |
