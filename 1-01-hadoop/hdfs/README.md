# Hadoop

> **一句话定位**：Hadoop 提供分布式文件系统 HDFS 与资源调度 YARN，是 Hive 的存储与计算底座。本仓以 3.3.6 单容器伪集群部署。

> **本文解决什么**：给出 Hadoop 的部署基线、端口分配与文档导航。
>
> **适用谁**：在本机部署学习 Hadoop 的初学者。
>
> **读完能做什么**：确认基线，进入安装教程或使用文档学习。

---

## 一、部署基线

| 项目 | 取值 |
| --- | --- |
| 镜像 | apache/hadoop:3.3.6 |
| 形态 | 单容器伪集群，NameNode、DataNode、ResourceManager、NodeManager 四进程同容器 |
| 网络 | whd-net，固定 IP 172.30.0.25 |
| 用户 | 容器以 root 运行（-u 0:0），Hadoop 各进程经 *_USER=root 环境变量声明 |
| 架构 | 官方镜像仅 linux/amd64，arm64 上 --platform linux/amd64 模拟运行 |
| 内存 | 四个 JVM 各限堆 512m，容器合计约 3G |
| 数据目录 | $(pwd)/1-01-hadoop/hdfs/data/namenode 与 datanode，宿主绑定挂载 |
| 配置目录 | $(pwd)/1-01-hadoop/hdfs/conf，共六份文件，只读挂载 |

版本选择依据：Spark 3.5.x 的 hadoop3 构建线基于 Hadoop 3.3.x，Hive 3.1.3 官方镜像内置 Hadoop 3.1.0，3.3.6 是两侧咬合最稳的版本。

## 二、端口分配

| 端口 | 宿主 | 用途 |
| --- | --- | --- |
| 9000 | 19002 | HDFS NameNode RPC，fs.defaultFS |
| 9870 | 9870 | NameNode Web UI |
| 8088 | 18088 | YARN ResourceManager Web UI |
| 9864/9866/8031 等 | 不映射 | DataNode、RM 内部端口，仅容器与 whd-net 内使用 |

分配避让：9000 宿主侧被 MinIO S3 API 占用，改映射 19002。YARN UI 避开 Superset 的宿主 8088，改 18088。

## 三、目录结构

| 目录 | 内容 |
| --- | --- |
| conf/ | core-site、hdfs-site、yarn-site、mapred-site、capacity-scheduler、hadoop-env、log4j 七份 |
| data/namenode | NameNode 元数据落盘 |
| data/datanode | DataNode 数据块落盘 |

两个 data 目录为运行时数据，不入库，由 .gitignore 排除。

## 四、文档导航

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | HDFS 与 YARN 的角色分工，单容器方案的数据流 |
| 安装教程-mac.md | 怎么装、怎么验收 |
| 基本使用.md | 装完后怎么操作 HDFS 与提交 MR 作业 |
