# Fluentd

> **一句话定位**：本目录是 Fluentd 日志归档样例组件，链路是 tail 日志文件按天归档写入 MinIO。

> **本文解决什么**：说明本目录文件构成、Fluentd 在本仓的定位与快速启动方法。
>
> **适用谁**：需要把日志长期归档到 S3 兼容对象存储的工程师。
>
> **读完能做什么**：构建 fluentd-s3:1.19.4 镜像，启动归档，完成 MinIO 写入验收。

## 一、文件清单

| 文件或目录 | 作用 |
| --- | --- |
| Dockerfile | 官方 debian 镜像加 fluent-plugin-s3 插件 |
| docker-compose.whd.yml | 编排单容器，凭据复用 MinIO 的 .env |
| conf/fluent.conf | tail 输入 + s3 输出，按天分文件 |
| data/ | pos 断点与 buffer 缓存，不入库 |
| logs/ | 样例采集文件 app.log，不入库 |
| README.md | 本册导航 |
| 基本原理.md | 归档机制与选型定位 |
| 安装教程-mac.md | macOS 构建与启动流程 |
| 基本使用.md | 归档验证与排查 |

## 二、在本仓的定位

写 S3 兼容对象存储选 Fluentd：fluent-plugin-s3 直写桶并压缩，Garage、MinIO 这类自建存储都能接。Filebeat 的 S3 是输入端，Flume 无 S3 sink，都不承担该链路。

本仓 Fluentd 只做日志归档，即长期归档低成本场景。采集进 Kafka 或写 HDFS 的链路由 Filebeat 与 Flume 承担。

## 三、快速启动

镜像不存在时先构建（命令从仓库根目录执行）。

```bash
docker pull fluent/fluentd:v1.19.4-debian-2.1
docker build -t fluentd-s3:1.19.4 $(pwd)/2-02-integration/fluentd
```

依赖 minio 容器运行。确认后启动。

```bash
docker compose -f $(pwd)/2-02-integration/fluentd/docker-compose.whd.yml up -d
```

验收与操作步骤见安装教程与基本使用两册。
