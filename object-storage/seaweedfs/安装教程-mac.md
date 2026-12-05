# SeaweedFS 安装

> **核对时点**：2026-12-05 在 macOS 与 Docker Desktop 实测通过。镜像 chrislusf/seaweedfs:4.47 为本仓固定基线，镜像为 arm64 原生，无需指定平台。

本文是 macOS 与 Docker Desktop 的 SeaweedFS 单节点安装流程。形态为一个容器以 mini 模式启动，内联 master、volume、filer、S3 网关与 Admin UI，接入 whd-net。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| SeaweedFS | chrislusf/seaweedfs:4.47 |
| 形态 | mini 模式，单容器单盘 |
| 固定 IP | 172.30.0.23 |
| 宿主端口 | 18330、18331、18333、18335、18336 |
| 共享网络 | whd-net |
| 内存下限 | 16G |

本教程不动 MinIO 与 RustFS 的数据目录。SeaweedFS 与两者并存。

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
lsof -nP -iTCP:18330 -iTCP:18331 -iTCP:18333 -iTCP:18335 -iTCP:18336 -sTCP:LISTEN
```

预期输出：无行。存在输出时先处理占用进程。宿主端口只改 -p 左侧，容器内端口保持官方默认。下表为本次映射。

| 服务 | 容器内端口 | 宿主端口 | 避让说明 |
| --- | --- | --- | --- |
| S3 网关 | 8333 | 18330 | 避开 MinIO 9000 与 RustFS 19000 |
| master HTTP | 9333 | 18331 | master UI 与 HTTP API |
| volume HTTP | 9340 | 18333 | mini 默认端口，避开 Kafbat UI 宿主 18080 |
| filer HTTP | 8888 | 18335 | filer UI 与免签名读写 |
| Admin UI | 23646 | 18336 | 表单登录，只读账号与管理账号 |

容器内 gRPC 端口不映射宿主。容器间通信走 whd-net，用服务名加容器内端口。WebDAV 7333 与 Iceberg REST 8181 不映射宿主。五个宿主端口未在 code-wiki 端口表登记，实测无占用。历史组件占用的 18080 归 Kafbat UI，18081 归 SeaTunnel，SeaweedFS 不再使用。

④ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^seaweedfs$'
```

预期输出：无行。

⑤ 查询固定 IP 占用。

```bash
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

预期输出：无行包含 172.30.0.23。下表为 code-wiki 登记的 whd-net 分配基线。SeaweedFS 按新常驻组件规则顺延取号。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p object-storage/seaweedfs/data
```

预期输出：无报错。目录下出现 data 子目录。

### 3.2 写 .env

把 object-storage/seaweedfs/.env.example 复制为 object-storage/seaweedfs/.env。各占位符替换为自定义值。不要使用示例默认值。

```bash
cp object-storage/seaweedfs/.env.example object-storage/seaweedfs/.env
chmod 600 object-storage/seaweedfs/.env
```

预期输出：无报错。文件权限为 600。

### 3.3 写 s3.json

s3.json 放在 conf 目录，定义 S3 网关凭据。从项目根目录执行，先建目录并加载 .env，再用 heredoc 生成文件：

```bash
mkdir -p object-storage/seaweedfs/conf
set -a
. object-storage/seaweedfs/.env
set +a
cat > object-storage/seaweedfs/conf/s3.json <<EOF
{
  "identities": [
    {
      "name": "anonymous",
      "actions": ["Read"]
    },
    {
      "name": "admin",
      "credentials": [
        {
          "accessKey": "${SEAWEEDFS_AK}",
          "secretKey": "${SEAWEEDFS_SK}"
        }
      ],
      "actions": ["Admin", "Read", "Write", "List", "Tagging"]
    },
    {
      "name": "reader",
      "credentials": [
        {
          "accessKey": "${SEAWEEDFS_READ_AK}",
          "secretKey": "${SEAWEEDFS_READ_SK}"
        }
      ],
      "actions": ["Read", "List"]
    },
    {
      "name": "writer",
      "credentials": [
        {
          "accessKey": "${SEAWEEDFS_WRITE_AK}",
          "secretKey": "${SEAWEEDFS_WRITE_SK}"
        }
      ],
      "actions": ["Admin", "Read", "Write", "List", "Tagging"]
    }
  ]
}
EOF
chmod 600 object-storage/seaweedfs/conf/s3.json
```

预期输出：无报错。文件权限为 600。四个身份依次为 anonymous、admin、reader 与 writer。reader 上传返回 403，writer 上传与建桶成功。writer 带 Admin，用于建桶与删桶。改凭据后重跑本步，再按 3.5 重建容器。

### 3.4 拉取镜像

```bash
docker pull chrislusf/seaweedfs:4.47
```

预期输出：末行为 Status: Downloaded newer image for chrislusf/seaweedfs:4.47。

### 3.5 启动容器

先加载凭据变量。

```bash
set -a
. object-storage/seaweedfs/.env
set +a
```

再启动容器。

```bash
docker rm -f seaweedfs
docker run -d \
  --name seaweedfs \
  --restart unless-stopped \
  --network whd-net \
  --ip 172.30.0.23 \
  -p 18331:9333 \
  -p 18333:9340 \
  -p 18335:8888 \
  -p 18330:8333 \
  -p 18336:23646 \
  -v "$(pwd)/object-storage/seaweedfs/data:/data" \
  -v "$(pwd)/object-storage/seaweedfs/conf/s3.json:/etc/seaweedfs/s3.json:ro" \
  chrislusf/seaweedfs:${SEAWEEDFS_TAG} \
  mini -dir=/data -master.volumeSizeLimitMB=1024 \
  -s3 -s3.config=/etc/seaweedfs/s3.json \
  -admin.port=23646 -admin.user="$SEAWEEDFS_ADMIN_USER" \
  -admin.password="$SEAWEEDFS_ADMIN_PWD" \
  -admin.readOnlyUser="$SEAWEEDFS_ADMIN_RO_USER" \
  -admin.readOnlyPassword="$SEAWEEDFS_ADMIN_RO_PWD"
```

预期输出：容器 ID。无端口冲突报错。

| 参数 | 为什么 |
| --- | --- |
| --name seaweedfs | 容器名固定，服务名与容器名一致 |
| --restart unless-stopped | Docker Desktop 重启后容器自动拉起 |
| --network whd-net | 接入共享网络，其他容器按服务名互访 |
| --ip 172.30.0.23 | 固定 IP，重建必带，漏带会动态漂移 |
| -p 18331:9333 | master HTTP，master UI 与 HTTP API |
| -p 18333:9340 | volume HTTP，mini 默认端口与卷状态接口 |
| -p 18335:8888 | filer HTTP，目录树与免签名读写 |
| -p 18330:8333 | S3 网关，客户端走 S3 协议的入口 |
| -p 18336:23646 | Admin UI，带表单登录的图形管理台 |
| 不映射 gRPC 端口 | 容器间走 whd-net，宿主无需访问 |
| -v data:/data | 卷数据、filer 元数据与 master 状态全在 /data |
| -v conf/s3.json:ro | 四个 S3 身份的凭据配置，改配置重建容器生效 |
| mini | 内联启动 master、volume、filer、S3、Admin UI 等组件 |
| -master.volumeSizeLimitMB=1024 | 单卷容量上限 1024 MB，写满转只读并开新卷 |
| -s3 -s3.config | 开启 S3 网关并指定凭据文件 |
| -admin.user 与 -admin.password | Admin UI 管理员账号 |
| -admin.readOnlyUser 与 -admin.readOnlyPassword | Admin UI 只读账号 |

容器以 root 启动后自动把 /data 属主改为容器内 seaweed 用户，无需手工 chown。mini 是镜像默认入口，本文显式传 mini 命令，带上完整参数便于复现。

## 四、启动与验证

容器启动后各服务约 20 秒内就绪。leader 选举与卷注册完成前，个别请求报连接关闭属正常现象，等 20 秒再测。

① 查看容器状态。

```bash
docker ps --filter name=seaweedfs --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
```

预期输出：seaweedfs 状态为 Up，端口映射包含 18330、18331、18333、18335 与 18336。

② 逐个调用健康接口。

```bash
curl -s -o /dev/null -w 'master %{http_code}\n' http://localhost:18331/
curl -s -o /dev/null -w 'volume %{http_code}\n' http://localhost:18333/status
curl -s -o /dev/null -w 'filer %{http_code}\n' http://localhost:18335/
curl -s -o /dev/null -w 's3 %{http_code}\n' http://localhost:18330/healthz
```

预期输出：四行均为 200。

③ filer 免签名读写。

```bash
echo 'hello seaweedfs' > /tmp/hello.txt
curl -s -F file=@/tmp/hello.txt http://localhost:18335/test/hello.txt
curl -s http://localhost:18335/test/hello.txt
```

预期输出：第一行返回 name 与 size 的 JSON，第二行输出 hello seaweedfs。

④ 容器间服务名互访。

```bash
docker run --rm --network whd-net alpine:3.20 \
  sh -c 'wget -q -O- http://seaweedfs:8333/healthz && echo " 容器互访 OK"'
```

预期输出：OK 与 容器互访 OK。失败时检查目标容器是否接入 whd-net。

⑤ Admin UI 表单登录。浏览器打开 http://localhost:18336，自动跳转到 /login。用 .env 中的 SEAWEEDFS_ADMIN_USER 与 SEAWEEDFS_ADMIN_PWD 登录。只读账号用 SEAWEEDFS_ADMIN_RO_USER 与 SEAWEEDFS_ADMIN_RO_PWD。

命令行验收需带 CSRF token，示例如下：

```bash
set -a; . object-storage/seaweedfs/.env; set +a
JAR=/tmp/seaweed-admin-cookie
curl -s -c "$JAR" http://localhost:18336/login >/dev/null
TOKEN=$(curl -s -b "$JAR" http://localhost:18336/login | grep -oE 'name="csrf_token" value="[^"]+"' | sed 's/.*value="//;s/"//')
curl -s -b "$JAR" -c "$JAR" -D - -o /dev/null -X POST \
  --data-urlencode "csrf_token=$TOKEN" \
  --data-urlencode "username=$SEAWEEDFS_ADMIN_USER" \
  --data-urlencode "password=$SEAWEEDFS_ADMIN_PWD" \
  http://localhost:18336/login | grep -i '^location:'
```

预期输出：Location: /admin。错误口令返回 Location: /login?error=Invalid credentials。

![00](../../images/object-storage/seaweedfs/00.png)

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps 查 seaweedfs | 状态为 Up |
| 固定 IP | docker inspect seaweedfs | 地址为 172.30.0.23/24 |
| 网络接入 | docker inspect seaweedfs | Networks 包含 whd-net |
| 端口映射 | docker ps 查端口 | 五个端口均已映射，无 gRPC 端口 |
| master 健康 | curl 访问 18331 | 返回 200 |
| volume 健康 | curl 访问 18333/status | 返回 200 |
| filer 健康 | curl 访问 18335 | 返回 200 |
| S3 健康 | curl 访问 18330/healthz | 返回 200 |
| Admin UI 登录 | 浏览器访问 18336 | 跳转 /login，管理员与只读账号均可登录 |
| 错误口令拒绝 | 提交错误口令 | 跳转 /login?error=Invalid credentials |
| filer 读写 | 上传后立即回读 | 内容一致 |
| 服务名互访 | 临时容器 wget seaweedfs:8333 | 输出 OK |
| reader 权限 | mc ls 与 mc cp 对比 | 列桶成功，上传 403 |
| writer 权限 | mc cp 与 mc mb | 上传与建桶成功 |
| 匿名写拒绝 | 匿名 PUT 到 18330 | 返回 403 |
| 凭据隔离 | 查看 .env 与 conf/s3.json 权限 | 权限均为 600 |
| stop/start 持久化 | 重启后 mc ls | 桶与对象保留 |



## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动即退出 | 端口被占用或 IP 冲突 | 用 lsof 查端口、docker network inspect 查 IP 占用后重建 |
| s3 healthz 返回 000 或连接关闭 | 服务未就绪或 leader 未选出 | 等 20 秒重测，仍失败看 docker logs seaweedfs |
| S3 写入返回 403 | 凭据与 conf/s3.json 不一致 | 确认 mc alias 用 .env 凭据，或重建容器加载新配置 |
| filer 写入返回 500 | data 目录权限异常 | 容器入口会自动 chown，确认挂载路径未被别的进程占用 |
| 容器间访问失败 | 未接入 whd-net | 重建时保留 --network whd-net 与 --ip 172.30.0.23 |
| raft 日志报 Not current leader | 启动期选举未完成 | 属正常过程，等 leader 日志出现即可 |
| Admin UI 提示 Invalid CSRF token | 提交时未带页面 token 或 Cookie | 先 GET /login 取 token 与 Cookie，再提交 |
| Admin UI 提示 Invalid credentials | 账号或口令不匹配 | 核对 .env 中 ADMIN_USER 与 ADMIN_PWD |

2026-12-05 实测记录：第二章各复核命令、第三章安装命令、第四章验证命令在本机全部执行通过。
