# 安装教程

> 核对时点：2026-12-05 整理，命令与配置按 Fluentd v1.19 与 fluent-plugin-s3 官方文档编写。
> 本章流程在 macOS 与 Docker Desktop 上执行，验收判据见第六章表格。
> Fluentd 无带 s3 插件的官方镜像，本仓用 Dockerfile 在官方 debian 镜像上装插件，基线固定为 v1.19.4-debian-2.1。

本文给出 macOS 单节点安装流程。
读者完成本章后，可启动 Fluentd 并完成 MinIO 归档验收。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| Fluentd | v1.19.4-debian-2.1（2026-11 发布，多架构 arm64 原生） |
| 插件 | fluent-plugin-s3，gem 安装最新版 |
| 形态 | 单容器单 agent，tail 输入写 MinIO |
| 固定 IP | 172.30.0.30 |
| 宿主端口 | 无映射，本组件不对外提供服务 |
| 共享网络 | whd-net |
| 依赖容器 | minio（S3 API 9000） |
| 凭据 | 1-02-object-storage/minio/.env 的 MINIO_AK 与 MINIO_SK |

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

③ 确认 minio 容器运行。

```bash
docker ps --format '{{.Names}}\t{{.Status}}' | grep -E '^minio\s'
```

预期输出：一行 minio，状态为 Up。
minio 容器处于 Paused 状态时先执行 docker unpause minio。

④ 确认凭据文件存在。

```bash
test -f $(pwd)/1-02-object-storage/minio/.env && echo ok
```

预期输出：ok。

⑤ 确认 IP 172.30.0.30 空闲。

```bash
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}' | grep '\.30'
```

预期输出：无行。
存在输出时，先停占号容器或另取空闲号并同步改编排文件与登记表。

⑥ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^fluentd$'
```

预期输出：无行。

## 三、构建镜像

命令从仓库根目录执行。gem 安装含下载，全程数分钟。

```bash
docker pull fluent/fluentd:v1.19.4-debian-2.1
docker build -t fluentd-s3:1.19.4 $(pwd)/2-02-integration/fluentd
```

预期输出末行：naming to docker.io/library/fluentd-s3:1.19.4。

构建成功后核对插件。

```bash
docker run --rm fluentd-s3:1.19.4 fluent-gem list | grep fluent-plugin-s3
```

预期输出：fluent-plugin-s3 开头的一行。

## 四、建归档桶

归档写入专用桶 fluentd-logs。桶不存在时插件上传报错，先建桶。
凭据取自 1-02-object-storage/minio/.env，命令里的占位符替换为文件中 MINIO_AK 与 MINIO_SK 的取值。

```bash
docker run --rm --network whd-net minio/mc sh -c \
  "mc alias set local http://minio:9000 <AK> <SK> && mc mb local/fluentd-logs"
```

预期输出：Added `local` successfully 与 Bucket created successfully。

## 五、编排与配置文件

以下文件已随仓库给出，此处给全文便于核对。
文件路径为 2-02-integration/fluentd/ 下相对路径。

### 5.1 编排文件 docker-compose.whd.yml

```yaml
name: fluentd

services:
  fluentd:
    image: fluentd-s3:1.19.4
    container_name: fluentd
    hostname: fluentd
    user: "0:0"
    volumes:
      - ./conf/fluent.conf:/fluentd/etc/fluent.conf:ro
      - ./data:/fluentd/buffer
      - ./logs:/logs:ro
    command:
      - fluentd
      - -c
      - /fluentd/etc/fluent.conf
    env_file:
      # 单一凭据来源，本组件不重复维护 .env
      - ../../1-02-object-storage/minio/.env
    networks:
      whd-net:
        # 05 别名表顺延：Filebeat .29 之后取最小空号 .30
        ipv4_address: 172.30.0.30
        aliases:
          - fluentd
    restart: unless-stopped

networks:
  whd-net:
    external: true
```

### 5.2 配置文件 conf/fluent.conf

```conf
# Fluentd 配置：tail 宿主日志文件，按天归档写 MinIO（S3 兼容）
# 凭据经环境变量注入，取自 1-02-object-storage/minio/.env
# 链路：/logs/app.log → tag s3.access → 桶 fluentd-logs 路径 fluentd/日期.gz
<source>
  @type tail
  path /logs/app.log
  pos_file /fluentd/buffer/app.log.pos
  tag s3.access
  <parse>
    @type none
  </parse>
</source>

<match s3.**>
  @type s3
  aws_key_id "#{ENV['MINIO_AK']}"
  aws_sec_key "#{ENV['MINIO_SK']}"
  s3_bucket fluentd-logs
  # MinIO 为自建 S3 兼容存储，必须 path style 访问，不能走桶名虚拟域名
  s3_endpoint http://minio:9000
  s3_region us-east-1
  force_path_style true
  path fluentd/
  time_slice_format %Y%m%d
  # 每个时间片关闭后 60 秒内收尾上传
  time_slice_wait 1m
  utc
  <buffer>
    @type file
    path /fluentd/buffer/s3
    chunk_limit_size 16m
    flush_interval 10s
    retry_max_times 5
  </buffer>
</match>
```

## 六、启动与验收

启动。

```bash
docker compose -f $(pwd)/2-02-integration/fluentd/docker-compose.whd.yml up -d
```

预期输出末行：Started。

启动日志确认监听成功。

```bash
docker logs fluentd 2>&1 | grep -c ' fluentd '
```

预期输出：大于 0。

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps --format {{.Names}} | 列表含 fluentd，状态 Up |
| 固定 IP 生效 | docker inspect fluentd --format {{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} | 输出 172.30.0.30 |
| MinIO 归档 | 向宿主 2-02-integration/fluentd/logs/app.log 追加一行，约 70 秒后执行 docker run --rm --network whd-net minio/mc sh -c "mc alias set local http://minio:9000 <AK> <SK> && mc ls local/fluentd-logs/fluentd/" | 出现当天日期命名的 .gz 对象 |
| 重启续传 | 重启容器后追加新行再查看桶 | 新内容进新对象，旧对象不重复不丢失 |
