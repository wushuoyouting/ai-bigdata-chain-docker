# Polaris 本地实践文档

> 一句话结论：本目录讲 Apache Polaris 的安装与使用。Polaris 是 Iceberg REST Catalog 服务，让多引擎通过统一协议共享表。本机已实测 ClickHouse 通过 REST 完成 Iceberg 建表、写入与读回。

> 本文解决什么：说明组件定位、文档导航、版本基线、端口与目录约定。
>
> 适用谁：想在本机用 REST Catalog 管理 Iceberg 表的工程师。
>
> 读完能做什么：找到目标文档，按版本安装，再做客户端接入。

---

## 一、文档清单

组件根目录只放职责文档与导航。安装教程按版本分目录，按形态分文件。

| 文档 | 路径 | 内容 | 适用场景 |
| --- | --- | --- | --- |
| 基本原理 | 基本原理.md | 定位、实体模型、REST 协议、凭证下发、持久化 | 理解行为边界 |
| 安装教程 | install/v1.9.0/standalone.md | 建库建 schema、bootstrap、启动、建 Catalog | 本机搭环境 |
| 基本使用 | 基本使用.md | 管理 API、授权、引擎接入、旧表迁移 | 装完后操作 |

推荐按基本原理、安装教程、基本使用的顺序阅读。只关心命令的读者，可直接从安装教程进入。

## 二、环境说明

① Polaris 是独立服务，实现 Iceberg REST Catalog 协议。
② 它只服务 Iceberg。Paimon、Hudi、Delta 各有自己的 Catalog 方案。
③ 持久化用现有 PostgreSQL，库 polaris_meta，schema polaris_schema。
④ 对象存储用现有 MinIO。MinIO 无 STS，本机用 --no-sts 退化配置。
⑤ 引擎侧仍要装表格式 jar。Polaris 解决表的入口与权限，不解决文件解析。

## 三、版本基线

| 项 | 取值 |
| --- | --- |
| Polaris | 1.9.0 |
| 服务端镜像 | apache/polaris:1.9.0 |
| 管理工具镜像 | apache/polaris-admin-tool:1.9.0 |
| 持久化 | PostgreSQL 14.20，relational-jdbc |
| 对象存储 | MinIO，http://minio:9000 |
| 形态 | 单容器 |

版本固定，不用 latest。升级前先核对 schema 版本与迁移脚本。

## 四、端口与目录

| 项 | 取值 |
| --- | --- |
| 网络 | whd-net，172.30.0.0/24 |
| 静态 IP | 172.30.0.4，Iceberg 基线分配 |
| Catalog API | 宿主 8181，容器 /api/catalog |
| 管理端口 | 宿主 8182，容器 /q/health/ready |
| 持久化库 | polaris_meta，schema polaris_schema |
| 数据目录 | MinIO 的 s3://lakehouse/iceberg/ |
| 安装目录 | install/v1.9.0/ |

宿主 8181 与 8182 安装前须查占用。冲突时只改映射左侧端口。

## 五、来源与约定

① 文档基于 Polaris 1.9.0 官方发布文档编写。
② 安装命令按本机实测环境写，IP 与端口已核对。
③ 口令一律用占位符，实际值存本机环境变量，不进仓库。
④ 实测服务端与管理工具镜像均不含 polaris CLI，管理操作一律走 API。
⑤ ClickHouse 26.8 不支持 oauth2_server_uri 设置，须设 vended_credentials=false。
⑥ ClickHouse 的 DataLakeCatalog 不支持 jdbc 类型 Catalog，旧表须先注册进 Polaris。
⑦ 本机两个 Catalog 承接旧表：iceberg_catalog 15 张，iceberg_doris_catalog 14 张。另有 9 条旧记录文件已删，未迁。

## 六、本篇小结

1. 本目录是 Polaris 文档的唯一入口。
2. Polaris 是 Iceberg REST Catalog，只服务 Iceberg。
3. 本机方案是单容器加 PostgreSQL 持久化，复用 MinIO。
4. 安装教程按版本分目录，当前版本为 v1.9.0。
5. 原理、安装、使用分册存放，按需跳读。
