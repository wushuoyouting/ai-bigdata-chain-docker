# Flume

> **一句话定位**：本目录是 Flume 日志采集样例组件，主打链路是采集文件写入 HDFS，另配 Kafka 读写样例。

> **本文解决什么**：说明本目录文件构成、Flume 在本仓的定位与快速启动方法。
>
> **适用谁**：需要把本机或容器内日志采集进 HDFS 或 Kafka 的工程师。
>
> **读完能做什么**：构建 flume:1.11.0 镜像，启动 agent，完成一条采集链路。

## 一、文件清单

| 文件或目录 | 作用 |
| --- | --- |
| Dockerfile | 构建 flume:1.11.0 镜像，基础镜像 eclipse-temurin:8-jre |
| docker-compose.whd.yml | 编排单容器 agent，默认跑 tail2hdfs，本地保留不入库 |
| conf/tail2hdfs.conf | tail 文件写入 HDFS，file channel |
| conf/tail2kafka.conf | tail 文件写入 Kafka topic flume-demo |
| conf/nc2kafka.conf | netcat 交互写入 Kafka topic flume-demo |
| conf/kafka2log.conf | 消费 topic flume-demo 输出到日志 |
| conf/log4j2.xml | 日志输出到控制台 |
| data/ | tail 源文件与 file channel 数据，不入库 |
| README.md | 本册导航 |
| 基本原理.md | 组件模型与选型边界 |
| 安装教程-mac.md | macOS 构建与启动流程 |
| 基本使用.md | 四个样例 agent 的操作步骤 |

## 二、在本仓的定位

按数据去向选采集器：写 HDFS 用 Flume，写 Doris 用 Filebeat 或 Fluent Bit，写对象存储用 Fluentd。本仓 Flume 只承担 HDFS 落地与 Kafka 中转两类链路。

写 Doris 与对象存储的采集器另行立项，不在本目录范围。

## 三、快速启动

镜像不存在时先构建（命令从仓库根目录执行）。

```bash
docker pull eclipse-temurin:8-jre
docker build -t flume:1.11.0 $(pwd)/2-01-messaging/flume
```

依赖 kafka 与 hadoop 容器运行。确认后启动。

```bash
docker compose -f $(pwd)/2-01-messaging/flume/docker-compose.whd.yml up -d
```

验收与操作步骤见安装教程与基本使用两册。
