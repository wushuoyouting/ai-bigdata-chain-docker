# 安装教程

> 核对时点：2026-12-05 整理，命令与配置按 Flume 1.11.0 官方文档编写。
> 本章流程在 macOS 与 Docker Desktop 上执行，验收判据见第六章表格。
> Flume 无官方 Docker 镜像，本仓用 Dockerfile 从官方发行包构建，基线固定为 1.11.0。

本文给出 macOS 单节点安装流程。
读者完成本章后，得到 flume:1.11.0 镜像并启动 tail2hdfs agent。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS，Apple Silicon 或 Intel |
| Docker | Docker Desktop 已安装且正在运行 |
| Flume | 1.11.0（2022-10 发布，当前最新稳定版） |
| Java | eclipse-temurin:8-jre，Flume 1.x 仅支持 Java 8 |
| 形态 | 单容器单 agent，默认跑 tail2hdfs |
| 固定 IP | 172.30.0.28 |
| 宿主端口 | 44444 |
| 共享网络 | whd-net |
| 依赖容器 | kafka（172.30.0.11）、hadoop（172.30.0.25） |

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

③ 确认依赖容器运行。

```bash
docker ps --format '{{.Names}}\t{{.Status}}' | grep -E '^(kafka|hadoop)\s'
```

预期输出：kafka 与 hadoop 两行，状态为 Up。
任一缺失时，先到对应目录执行编排启动。

④ 查询宿主端口占用。

```bash
lsof -nP -iTCP:44444 -sTCP:LISTEN
```

预期输出：无行。
存在输出时先处理占用进程，或只改编排文件里 -p 的左侧映射。

⑤ 确认 IP 172.30.0.28 空闲。

```bash
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}' | grep '\.28'
```

预期输出：无行。
存在输出时，先停占号容器或另取空闲号并同步改编排文件与登记表。

⑥ 确认容器名空闲。

```bash
docker ps -a --format '{{.Names}}' | grep '^flume$'
```

预期输出：无行。

## 三、拉取基础镜像并构建

命令从仓库根目录执行。
Flume 1.11.0 发行包约 70MB，构建含下载，全程数分钟。

```bash
docker pull eclipse-temurin:8-jre
docker build -t flume:1.11.0 $(pwd)/2-01-messaging/flume
```

预期输出末行：naming to docker.io/library/flume:1.11.0。

构建成功后核对镜像内依赖。

```bash
docker run --rm flume:1.11.0 ls /opt/flume/lib | grep -cE 'hadoop|kafka-clients'
```

预期输出：大于 0。
输出为 0 时，发行包未带 HDFS 与 Kafka 客户端 jar，需补 jar 后重建镜像再继续。

## 四、编排与配置文件

以下文件已随仓库给出，此处给全文便于核对。
文件路径为 2-01-messaging/flume/ 下相对路径。

### 4.1 编排文件 docker-compose.whd.yml

```yaml
# Flume 单容器 agent（默认跑 tail2hdfs，切换样例改 command 的 --name 与 --conf-file）
# 依赖同网络 kafka 容器与 hadoop 容器，接入唯一共享网络 whd-net
name: flume

services:
  flume:
    image: flume:1.11.0
    container_name: flume
    hostname: flume
    volumes:
      # conf 目录挂为独立目录，避免覆盖镜像内 /opt/flume/conf 的发行版文件
      - ./conf:/opt/flume/conf-agent:ro
      - ./data:/data
    ports:
      - "44444:44444"
    command:
      - /opt/flume/bin/flume-ng
      - agent
      - --name
      - tail2hdfs
      - --conf
      - /opt/flume/conf-agent
      - --conf-file
      - /opt/flume/conf-agent/tail2hdfs.conf
      - -Xmx256m
    networks:
      whd-net:
        # 05 别名表顺延：Hive HS2 .27 之后取最小空号 .28
        ipv4_address: 172.30.0.28
        aliases:
          - flume
    restart: unless-stopped

networks:
  whd-net:
    external: true
```

### 4.2 agent 配置

四个 agent 配置与日志配置全文如下。
conf 目录整体挂载到容器 /opt/flume/conf-agent，只读。

conf/tail2hdfs.conf：

```properties
tail2hdfs.sources = r1
tail2hdfs.channels = c1
tail2hdfs.sinks = k1

tail2hdfs.sources.r1.type = exec
tail2hdfs.sources.r1.command = tail -F /data/app.log
tail2hdfs.sources.r1.batchSize = 100

tail2hdfs.channels.c1.type = file
tail2hdfs.channels.c1.checkpointDir = /data/filechannel/checkpoint
tail2hdfs.channels.c1.dataDirs = /data/filechannel/data
tail2hdfs.channels.c1.capacity = 100000
tail2hdfs.channels.c1.transactionCapacity = 1000

tail2hdfs.sinks.k1.type = hdfs
tail2hdfs.sinks.k1.hdfs.path = hdfs://hadoop:9000/flume/logs/%Y%m%d
tail2hdfs.sinks.k1.hdfs.filePrefix = app
tail2hdfs.sinks.k1.hdfs.fileType = DataStream
tail2hdfs.sinks.k1.hdfs.rollInterval = 60
tail2hdfs.sinks.k1.hdfs.rollSize = 134217728
tail2hdfs.sinks.k1.hdfs.rollCount = 0
tail2hdfs.sinks.k1.hdfs.useLocalTimeStamp = true
tail2hdfs.sinks.k1.channel = c1
```

conf/tail2kafka.conf：

```properties
tail2kafka.sources = r1
tail2kafka.channels = c1
tail2kafka.sinks = k1

tail2kafka.sources.r1.type = exec
tail2kafka.sources.r1.command = tail -F /data/app.log
tail2kafka.sources.r1.batchSize = 100

tail2kafka.channels.c1.type = memory
tail2kafka.channels.c1.capacity = 10000
tail2kafka.channels.c1.transactionCapacity = 1000

tail2kafka.sinks.k1.type = org.apache.flume.sink.kafka.KafkaSink
tail2kafka.sinks.k1.kafka.bootstrap.servers = kafka:29092
tail2kafka.sinks.k1.kafka.topic = flume-demo
tail2kafka.sinks.k1.kafka.producer.acks = 1
tail2kafka.sinks.k1.channel = c1
```

conf/nc2kafka.conf：

```properties
nc2kafka.sources = r1
nc2kafka.channels = c1
nc2kafka.sinks = k1

nc2kafka.sources.r1.type = netcat
nc2kafka.sources.r1.bind = 0.0.0.0
nc2kafka.sources.r1.port = 44444

nc2kafka.channels.c1.type = memory
nc2kafka.channels.c1.capacity = 10000
nc2kafka.channels.c1.transactionCapacity = 1000

nc2kafka.sinks.k1.type = org.apache.flume.sink.kafka.KafkaSink
nc2kafka.sinks.k1.kafka.bootstrap.servers = kafka:29092
nc2kafka.sinks.k1.kafka.topic = flume-demo
nc2kafka.sinks.k1.kafka.producer.acks = 1
nc2kafka.sinks.k1.channel = c1
```

conf/kafka2log.conf：

```properties
kafka2log.sources = r1
kafka2log.channels = c1
kafka2log.sinks = k1

kafka2log.sources.r1.type = org.apache.flume.source.kafka.KafkaSource
kafka2log.sources.r1.kafka.bootstrap.servers = kafka:29092
kafka2log.sources.r1.kafka.topics = flume-demo
kafka2log.sources.r1.kafka.consumer.group.id = flume-demo-group
kafka2log.sources.r1.batchSize = 100

kafka2log.channels.c1.type = memory
kafka2log.channels.c1.capacity = 10000
kafka2log.channels.c1.transactionCapacity = 1000

kafka2log.sinks.k1.type = logger
kafka2log.sinks.k1.channel = c1
```

conf/log4j2.xml：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- 容器日志全部输出到控制台，便于 docker logs 查看 -->
<Configuration status="WARN">
  <Appenders>
    <Console name="CONSOLE" target="SYSTEM_OUT">
      <PatternLayout pattern="%d{yyyy-MM-dd HH:mm:ss} %-5p [%t] %c{1}.%M(%L) | %m%n"/>
    </Console>
  </Appenders>
  <Loggers>
    <Logger name="org.apache.flume" level="INFO"/>
    <Root level="INFO">
      <AppenderRef ref="CONSOLE"/>
    </Root>
  </Loggers>
</Configuration>
```

## 五、启动

命令从仓库根目录执行。

```bash
docker compose -f $(pwd)/2-01-messaging/flume/docker-compose.whd.yml up -d
```

预期输出末行：Started。

agent 启动日志以 tail2hdfs 为例，出现下列内容即启动完成。

```bash
docker logs flume 2>&1 | tail -5
```

预期输出包含：Sink counter started 和 Flume NG agent Started。

## 六、验收

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 镜像已构建 | docker images flume | 存在 flume:1.11.0 |
| 容器运行 | docker ps --format {{.Names}} | 列表含 flume，状态 Up |
| 固定 IP 生效 | docker inspect flume --format {{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} | 输出 172.30.0.28 |
| HDFS 落地 | 向宿主 2-01-messaging/flume/data/app.log 追加一行，60 秒后执行 docker exec hadoop hdfs dfs -ls /flume/logs | 出现日期目录，目录内出现非临时后缀文件 |
| Kafka 写入 | 向 app.log 追加一行，执行 docker exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic flume-demo --from-beginning --max-messages 5 | 消费输出包含追加行（需 agent 为 tail2kafka） |
| 重启不丢数据 | docker compose -f $(pwd)/2-01-messaging/flume/docker-compose.whd.yml restart，重启后重复 HDFS 落地检查 | 事件保留，topic 与 HDFS 文件仍在 |
