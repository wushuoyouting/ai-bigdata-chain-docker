# Milvus

> **一句话定位**：Milvus 是开源向量数据库。本仓以 standalone 形态部署两容器，向量数据本体复用 MinIO 存储。

> **本文解决什么**：给出 Milvus 的部署基线、端口分配与文档导航。
>
> **适用谁**：在本机部署学习 Milvus 的初学者。
>
> **读完能做什么**：确认基线，进入安装教程或使用文档学习。

---

## 一、部署基线

| 项目 | 取值 |
| --- | --- |
| Milvus 镜像 | milvusdb/milvus:v3.0.5 |
| etcd 镜像 | quay.io/coreos/etcd:v3.5.14 |
| 形态 | standalone，milvus 与 etcd 两个容器 |
| 网络 | whd-net |
| 对象存储 | 复用 minio 容器，桶 milvus，前缀 milvus |
| 数据库 | default，学习数据直接建在该库 |

## 二、端口分配

| 端口 | 用途 |
| --- | --- |
| 19530 | gRPC 与 RESTful v2 接口共用 |
| 9091 | healthz 健康检查与 metrics 指标 |
| 8000 | Attu 图形界面，可选项 |

分配避让：19530 与 9091 为 Milvus 专用。8000 启动 Attu 前用 lsof 查占用。

## 三、目录结构

| 目录 | 内容 |
| --- | --- |
| volumes/etcd | etcd 元数据落盘 |
| volumes/milvus | Milvus 本地运行时数据 |
| docker-compose.whd.yml | 编排文件，本地保留不随仓库发布 |
| .env | 桶名、前缀与 MinIO 口令 |

两个 volumes 目录为运行时数据，不入库，由 .gitignore 排除。

## 四、文档导航

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | standalone 内部角色与三类数据的存放位置 |
| 安装教程-mac.md | 怎么装、怎么验收 |
| 基本使用.md | 装完后怎么建集合、插向量、做检索 |
