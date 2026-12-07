# 安装教程

> 核对时点：2026-12-05 整理，命令与配置按 Filebeat 9.5 官方文档编写。
> 本章流程在 macOS 与 Docker Desktop 上执行，验收判据见第五章表格。
> 镜像 docker.elastic.co/beats/filebeat:9.5.7 发布于 2026-11-18，为 amd64 与 arm64 双架构官方镜像，无需本地构建。

本文给出 macOS 单节点安装流程。
读者完成本章后，可启动 Filebeat 并完成 Kafka 写入验收。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| Filebeat | docker.elastic.co/beats/filebeat:9.5.7 |
| 形态 | 单容器单 input，Kafka 输出 |
| 固定 IP | 172.30.0.29 |
| 宿主端口 | 无映射，本组件不对外提供服务 |
| 共享网络 | whd-net |
| 依赖容器 | kafka（172.30.0.11） |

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

③ 确认 kafka 容器运行。

```bash
docker ps --format '{{.Names}}\t{{.Status}}' | grep -E '^kafka\s'
```

预期输出：一行 kafka，状态为 Up。

④ 确认 IP 172.30.0.29 空闲。

```bash
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}' | grep '\.29'
```

预期输出：无行。
存在输出时，先停占号容器或另取空闲号并同步改编排文件与登记表。

⑤ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^filebeat$'
```

预期输出：无行。

## 三、拉取镜像

命令从仓库根目录执行。

```bash
docker pull docker.elastic.co/beats/filebeat:9.5.7
```

预期输出末行：Pull complete 或 Image is up to date。

## 四、编排与配置文件

以下文件已随仓库给出，此处给全文便于核对。
文件路径为 2-02-integration/filebeat/ 下相对路径。

### 4.1 编排文件 docker-compose.whd.yml

```yaml
name: filebeat

services:
  filebeat:
    image: docker.elastic.co/beats/filebeat:9.5.7
    container_name: filebeat
    hostname: filebeat
    # 官方镜像默认以 filebeat 用户运行，读宿主挂载日志与写 registry 需要提权
    user: "0:0"
    volumes:
      - ./filebeat.yml:/usr/share/filebeat/filebeat.yml:ro
      - ./data:/usr/share/filebeat/data
      - ./logs:/logs:ro
    command: ["-e", "--strict.perms=false"]
    networks:
      whd-net:
        # 05 别名表顺延：Flume .28 之后取最小空号 .29
        # 本组件只依赖别名 kafka:29092 互访，IP 用于登记与排障
        ipv4_address: 172.30.0.29
        aliases:
          - filebeat
    restart: unless-stopped

networks:
  whd-net:
    external: true
```

### 4.2 配置文件 filebeat.yml

```yaml
# Filebeat 配置：tail 宿主日志文件，输出到 Kafka
# 链路：/logs/app.log → topic filebeat-demo（JSON 行）→ Doris Routine Load（可选）
filebeat.inputs:
  - type: filestream
    id: applog-tail
    enabled: true
    paths:
      - /logs/app.log

output.kafka:
  hosts: ["kafka:29092"]
  topic: filebeat-demo
  required_acks: 1
  compression: gzip

# 容器内日志打到控制台，便于 docker logs 查看
logging.level: info
logging.to_files: false
```

## 五、启动与验收

启动。

```bash
docker compose -f $(pwd)/2-02-integration/filebeat/docker-compose.whd.yml up -d
```

预期输出末行：Started。

启动日志确认连接成功。

```bash
docker logs filebeat 2>&1 | grep -i 'Connection to broker'
```

预期输出：Connection to broker kafka:29092 established。

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps --format {{.Names}} | 列表含 filebeat，状态 Up |
| 固定 IP 生效 | docker inspect filebeat --format {{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} | 输出 172.30.0.29 |
| Kafka 写入 | 向宿主 2-02-integration/filebeat/logs/app.log 追加一行，执行 docker exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic filebeat-demo --max-messages 1 | 消费输出为 JSON 行，message 字段含追加内容 |
| 重启续传 | 重启容器后再追加一行再消费 | 新行只消费一次，无重复 |
