# Hive

> **一句话定位**：Hive 把 SQL 翻译成 MapReduce 执行，元数据由独立 Metastore 管理。本仓以 3.1.3 两容器部署，元数据复用宿主 PostgreSQL。

> **本文解决什么**：给出 Hive 的部署基线、端口分配与文档导航。
>
> **适用谁**：在本机部署学习 Hive 的初学者。
>
> **读完能做什么**：确认基线，进入安装教程或使用文档学习。

---

## 一、部署基线

| 项目 | 取值 |
| --- | --- |
| 镜像 | apache/hive:3.1.3，内置 Hadoop 3.1.0 与 Tez 0.10.4 |
| 形态 | 两容器：hive-metastore 与 hive-hiveserver2 |
| 网络 | whd-net，固定 IP 172.30.0.26 与 172.30.0.27 |
| 元数据库 | 宿主 PostgreSQL 14.20 的 hive_metastore 库（与 DolphinScheduler 同模式） |
| 表数据存储 | HDFS /warehouse，指向 hadoop 容器（hdfs://hadoop:9000） |
| 执行引擎 | MapReduce，小作业经 YARN 提交 |
| 架构 | 官方镜像 3.x 线仅 linux/amd64，arm64 上 --platform linux/amd64 模拟 |
| 用户 | 容器以 root 运行（-u 0:0） |

版本选择依据：Spark 3.5 内置 hive catalog 与 Flink 1.20 hive connector 官方支持上限都是 3.1.3，Hive 4 不在两者支持范围。

## 二、端口分配

| 容器 | 端口 | 宿主 | 用途 |
| --- | --- | --- | --- |
| hive-hiveserver2 | 10000 | 10000 | JDBC 与 beeline 入口 |
| hive-hiveserver2 | 10002 | 10002 | HiveServer2 Web UI |
| hive-hiveserver2 | 4040 | 不映射 | Spark UI 残留端口，无用 |
| hive-metastore | 9083 | 不映射 | Metastore thrift，供 HS2、Spark、Flink、Doris 经 whd-net 别名访问 |

分配避让：10000 与 10002 查无占用。9083 无需映射宿主，whd-net 内全组件可用 hive-metastore:9083 访问。

## 三、目录结构

| 目录 | 内容 |
| --- | --- |
| conf/hive-site.xml | 连接、仓库目录与鉴权项 |
| conf/core-site.xml | 挂进 Hive 容器的 hadoop 配置，指向 HDFS |

conf 下另备四份 hadoop 配置（core-site、hdfs-site、mapred-site、yarn-site），挂进 HiveServer2 容器，使作业提交配置与 hadoop 容器同源。元数据在宿主 PG，无本地数据目录。

## 四、文档导航

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | HS2、Metastore、HDFS 三者的分工与执行链路 |
| 安装教程-mac.md | 怎么装、怎么验收 |
| 基本使用.md | 装完后怎么用 beeline 建表插数查询 |
