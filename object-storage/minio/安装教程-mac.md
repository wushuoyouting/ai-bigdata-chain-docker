# 安装教程

> 本文是 macOS 与 Docker Desktop 的安装流程。命令从仓库根目录执行。本文只覆盖启动与验收。建桶与上传不在本文范围。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已启动 |
| 镜像 | minio/minio:RELEASE.2025-02-07T23-21-09Z |
| 平台参数 | --platform linux/amd64 |
| 形态 | 单容器，接入 whd-net |
| 固定 IP | 172.30.0.3 |
| S3 API 宿主端口 | 9000 |
| Console 宿主端口 | 9001 |
| 数据目录 | object-storage/minio/data |
| 凭据文件 | object-storage/minio/.env，权限 600 |

本机 Apple Silicon 为 arm64。现有镜像为 amd64。启动命令带 --platform linux/amd64。换 arm64 原生镜像时删除该参数。

## 二、安装前复核

① 确认 Docker 守护进程运行。

```bash
docker version --format 'Server {{.Server.Version}}'
```

预期输出：Server 段有版本号。

② 确认 whd-net 存在且地址无冲突。

```bash
docker network inspect whd-net \
  --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

预期输出：网络为 172.30.0.0/24。无行包含 172.30.0.3。下表是 whd-net 固定 IP 基线。

| 地址 | 用途 | 类型 |
| --- | --- | --- |
| 172.30.0.1 | 网关 | Docker |
| .2 | DolphinScheduler | 静态 |
| .3 | MinIO | 静态，本组件 |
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
| .24 | Garage | 静态 |
| .25 ~ .99 | 新常驻组件预留 | 登记后顺延取号 |
| .100 ~ .199 | 临时与调试容器 | 显式取号，随用随删 |
| .200 ~ .219 | 有状态组件预留 | 登记后使用 |
| .220 ~ .239 | 数据库与元数据库预留 | 登记后使用 |
| .240 ~ .254 | 保留不分配 | 不使用 |

临时容器显式指定 .100 至 .199 段地址。Milvus 的 standalone 与 etcd 是动态分配例外。

③ 查询端口占用。

```bash
lsof -nP -iTCP:9000 -iTCP:9001 -sTCP:LISTEN
```

预期输出：无行。下表为本次映射。

| 服务 | 容器内端口 | 宿主端口 | 避让说明 |
| --- | --- | --- | --- |
| S3 API | 9000 | 9000 | 避开 RustFS 19000、SeaweedFS 18330 |
| Console | 9001 | 9001 | 避开 RustFS 19001 |

冲突时只改 -p 左侧宿主端口。容器内端口保持官方默认。

④ 确认容器名空闲。

```bash
docker ps -a --filter name=minio --format '{{.Names}}\t{{.Status}}'
```

预期输出：无行。

⑤ 确认 BE 容器运行。

```bash
docker ps --filter name=doris-be --format '{{.Names}}\t{{.Status}}'
```

预期输出：doris-be 状态为 Up。BE 未运行时跳过 BE 视角验证。该项状态记未验证。

## 三、安装步骤

### 3.1 建目录并写 .env

```bash
mkdir -p object-storage/minio/data
cat > object-storage/minio/.env <<'EOF'
MINIO_TAG=RELEASE.2025-02-07T23-21-09Z
MINIO_AK=<MINIO_AK>
MINIO_SK=<MINIO_SK>
EOF
chmod 600 object-storage/minio/.env
```

预期输出：无报错。文件权限为 600。

把两个占位符换成随机字符串。口令至少 8 位。不要使用默认值。口令不含引号与 shell 特殊字符。固定 release tag，不用 latest。安装与验收只读取这三个变量。

| 变量 | 规则 |
| --- | --- |
| MINIO_TAG | RELEASE.YYYY-MM-DDTHH-MM-SSZ |
| MINIO_AK | 随机字符串，至少 8 位 |
| MINIO_SK | 随机字符串，与 MINIO_AK 不同 |

### 3.2 加载变量

```bash
set -a
. object-storage/minio/.env
set +a
DATA=$(pwd)/object-storage/minio/data
echo "MINIO_TAG=$MINIO_TAG AK_LOADED=${MINIO_AK:+yes}"
```

预期输出：包含固定 tag 与 AK_LOADED=yes。DATA 不写入 .env。

### 3.3 启动容器

```bash
docker rm -f minio

docker pull --platform linux/amd64 "minio/minio:$MINIO_TAG"

docker run -d \
  --platform linux/amd64 \
  --name minio \
  --network whd-net \
  --network-alias minio \
  --ip 172.30.0.3 \
  -p 9000:9000 \
  -p 9001:9001 \
  -e MINIO_ROOT_USER="$MINIO_AK" \
  -e MINIO_ROOT_PASSWORD="$MINIO_SK" \
  -v "$(pwd)/object-storage/minio/data:/data" \
  "minio/minio:$MINIO_TAG" \
  server /data --console-address ":9001"
```

预期输出：容器 ID。无端口冲突报错。

| 参数 | 作用 |
| --- | --- |
| --platform linux/amd64 | arm64 宿主运行 amd64 镜像 |
| --network whd-net --network-alias minio | 容器内用服务名互访 |
| --ip 172.30.0.3 | 固定 IP，重建必带 |
| -p 9000:9000 | S3 API 入口 |
| -p 9001:9001 | Console 入口 |
| MINIO_ROOT_USER | 根访问键 |
| MINIO_ROOT_PASSWORD | 根密钥 |
| -v $(pwd)/object-storage/minio/data:/data | 对象数据持久化 |
| --console-address ":9001" | 固定 Console 端口 |

不写 --console-address 时 Console 使用随机端口。宿主路径写 $(pwd)/ 加仓库相对路径。

## 四、启动与验证

① 等待健康接口。

```bash
for i in $(seq 1 24); do
  code=$(curl -s -o /dev/null -w '%{http_code}' \
    http://localhost:9000/minio/health/live 2>/dev/null || true)
  [ "$code" = "200" ] && { echo "MinIO 就绪"; break; }
  echo "第 ${i} 次未就绪，等待 5s"
  sleep 5
done
```

预期输出：MinIO 就绪。最多等待 2 分钟。

② 查看容器状态与日志。

```bash
docker ps --filter name=minio --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
docker logs --tail 50 minio
```

预期输出：状态为 Up。端口映射包含 9000 与 9001。

③ 登录 Console。

浏览器打开 http://localhost:9001。输入 .env 中的 MINIO_AK 与 MINIO_SK。确认 Console 首页可见。不建桶、不建 Access Key。

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:9001/login
```

预期输出：200。

![MinIO Console 登录页](../../images/object-storage/minio/00.png)

图 4-1：MinIO Console 登录页。

④ 验证同网络 DNS 与端口。

```bash
docker run --rm --network whd-net busybox:1.36 \
  sh -c 'nslookup minio && nc -zv minio 9000'
docker run --rm --network whd-net busybox:1.36 \
  wget -qO- http://minio:9000/minio/health/live && echo OK
```

预期输出：minio 解析出 IP。nc 显示 open。第二条命令输出 OK。

⑤ 验证 BE 视角。

```bash
docker exec doris-be sh -c 'getent hosts minio || nslookup minio'
docker exec doris-be bash -c 'echo > /dev/tcp/minio/9000 && echo OK'
docker exec doris-be sh -c 'wget -qO- http://minio:9000/minio/health/live && echo OK'
```

预期输出：解析出 IP。端口探测输出 OK。S3 Load 由 BE 下载文件。本机 curl 通不能代替 BE 视角。

⑥ 验证 stop/start 后数据保留。

```bash
ls -A "$DATA" | head
docker stop minio && docker start minio
curl -fsS http://localhost:9000/minio/health/live -o /dev/null -w '%{http_code}\n'
ls -A "$DATA" | head
```

预期输出：启停前后均有目录内容。健康接口返回 200。

⑦ 查看网络全貌。

```bash
docker network inspect whd-net \
  --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

预期输出：新增 minio。地址为 172.30.0.3/24。原有地址无漂移。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps 查 minio | 状态为 Up |
| 固定 IP | docker inspect minio | 地址为 172.30.0.3/24 |
| 网络接入 | docker inspect minio | Networks 包含 whd-net |
| 端口映射 | docker ps 查端口 | 9000 与 9001 已映射 |
| 健康接口 | curl 访问 /minio/health/live | 返回 200 |
| Console 登录页 | curl 访问 /login | 返回 200，浏览器登录成功 |
| 同网络 DNS | 临时容器 nslookup minio | 解析出 IP |
| 同网络端口 | 临时容器 nc -zv minio 9000 | 显示 open |
| BE 视角 | doris-be 解析并探测 9000 | 输出 OK |
| 持久化 | stop/start 前后 ls 数据目录 | 均有内容，health 为 200 |
| 凭据隔离 | 查看 .env 权限 | 权限为 600 |

BE 容器未运行时该项记未验证。BE 镜像无 wget 与 bash。用同网络临时容器替代。替代前提是 BE 已接入 whd-net。

## 六、故障速查

处理残留与重来时执行下列命令。

```bash
docker stop minio && docker start minio
docker logs -f minio --tail 100
docker rm -f minio
```

注意：清空数据会删除 Paimon warehouse。先确认备份再执行下列命令。

```bash
docker rm -f minio
rm -rf $(pwd)/object-storage/minio/data/*
mkdir -p $(pwd)/object-storage/minio/data
```

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | 口令短于 8 位 | 换至少 8 位口令 |
| exec format error | 镜像架构不匹配 | 检查 --platform |
| 端口映射失败 | 9000 或 9001 被占用 | 处理占用或改宿主端口左侧 |
| IP 冲突 | 172.30.0.3 被占用 | 查 whd-net 并释放 |
| health 非 200 | tag 不存在或拉取失败 | 查 docker logs 与 df -h |
| 挂卷后反复重启 | 目录权限或磁盘满 | docker logs minio，df -h |
| BE 侧 UnknownHost | BE 未接 whd-net 或写 localhost | endpoint 写 http://minio:9000 |
| 本机通容器不通 | 验证视角错误 | 做 BE 视角验证 |
| 把 9001 写进 s3.endpoint | Console 口不是 S3 API | 改 9000 |
| 签名不一致 | 使用 virtual-host 风格 | 客户端开启 path-style |
| 删容器后数据还在 | bind mount 保留 | 只有显式 rm -rf 才清数据 |

2026-11 本机实测覆盖复核与启动命令。实测覆盖健康接口与 Console 登录。实测覆盖同网络互访与 BE 视角。实测覆盖 stop/start 持久化。本文不建桶、不上传对象、不建 Access Key。单独停删 MinIO 不影响 Doris 与 DolphinScheduler。whd-net 不会被删除。
