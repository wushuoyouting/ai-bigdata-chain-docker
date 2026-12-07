# Filebeat

> **一句话定位**：本目录是 Filebeat 日志采集样例组件，链路是 tail 日志文件写入 Kafka，Doris 落地经 Kafka 中转。

> **本文解决什么**：说明本目录文件构成、Filebeat 在本仓的定位与快速启动方法。
>
> **适用谁**：需要把日志文件采集进 Kafka 再进 Doris 的工程师。
>
> **读完能做什么**：拉取 filebeat:9.5.7 镜像，启动采集，完成 Kafka 写入验收。

## 一、文件清单

| 文件或目录 | 作用 |
| --- | --- |
| docker-compose.whd.yml | 编排单容器，本地保留不入库 |
| filebeat.yml | filestream 输入 + Kafka 输出 |
| data/ | registry 断点文件，不入库 |
| logs/ | 样例采集文件 app.log，不入库 |
| README.md | 本册导航 |
| 基本原理.md | 采集机制与选型定位 |
| 安装教程-mac.md | macOS 拉取与启动流程 |
| 基本使用.md | 采集验证与 Doris Routine Load 对接 |

## 二、在本仓的定位

Filebeat 无内置 Doris 输出。本仓链路是 Filebeat 写 Kafka，Doris 用 Routine Load 消费 topic。该链路同时是实时日志分析的标准形态：Filebeat 采集进 Kafka，多消费端分别落 Doris、HDFS 与对象存储。

Doris 直接 Stream Load 场景由 Fluent Bit 或 Doris 官方 beats 插件承担，本仓暂不建目录。

## 三、快速启动

镜像为官方多架构镜像，直接拉取（命令从仓库根目录执行）。

```bash
docker pull docker.elastic.co/beats/filebeat:9.5.7
```

依赖 kafka 容器运行。确认后启动。

```bash
docker compose -f $(pwd)/2-02-integration/filebeat/docker-compose.whd.yml up -d
```

验收与操作步骤见安装教程与基本使用两册。
