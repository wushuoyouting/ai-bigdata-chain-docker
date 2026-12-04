# REST Catalog 实现清单

> **一句话结论**：REST Catalog 是协议，不是某一款产品。Polaris 是一个实现。开源实现有 Polaris、Lakekeeper、Gravitino、Unity Catalog OSS、Nessie 与新版 HMS。云托管实现有 Snowflake Horizon、Databricks Unity Catalog、AWS Glue 等。

> **本文解决什么**：列出主流 REST Catalog 实现，讲清各实现的定位与边界，给出本机选型结论。
>
> **适用谁**：已装 Polaris，想知道有哪些替代实现，以及何时需要第二个 Catalog 的工程师。
>
> **读完能做什么**：区分协议与产品，按场景判断实现，知道本机当前的落点。

---

## 一、协议不是产品

REST Catalog 定义引擎与 Catalog 之间的 HTTP 接口。

引擎通过这套接口找表、提交快照、读取配置。产品负责元数据、权限、凭证与运维。

| 层 | 职责 | 例子 |
| --- | --- | --- |
| 协议 | 定义请求与响应 | Iceberg REST Catalog API |
| 实现 | 提供服务端与权限模型 | Polaris、Lakekeeper、Glue |
| 客户端 | 调协议读写表 | Flink、Spark、Doris、ClickHouse |

JDBC 与 HMS 是另外两类 Catalog 实现。它们不走 REST 协议。

Polaris 服务端用 PostgreSQL 持久化元数据。这属于服务端内部存储，不改变它对客户端暴露 REST 协议的事实。

## 二、开源实现

下表覆盖主流开源实现。能力描述按公开资料整理，版本与商业策略以项目官网为准。

| 实现 | 归属 | 定位 | 关键能力 | 主要边界 |
| --- | --- | --- | --- | --- |
| Polaris | Apache 顶级项目 | Iceberg 优先的 REST Catalog | 两级 RBAC、目录联邦、凭证下发、表维护 | 无内置 UI，无血缘 |
| Lakekeeper | Vakamo 主导 | Rust 写的轻量服务 | 单二进制、OpenFGA 权限、细粒度凭证 | 策略即代码与自动维护属付费版 |
| Gravitino | Apache 顶级项目 | 联邦式元数据层 | 统一 Hive、Iceberg、JDBC、文件与模型 | 无多表事务，REST 多为代理层 |
| Unity Catalog OSS | LF AI 与 Data 沙箱 | 多格式治理目录 | Delta 与 Iceberg，文件、函数与模型 | 无 ABAC，无自动血缘 |
| Nessie | 独立开源项目 | Git 式 Catalog | 分支、标签、多表原子提交 | REST 支持标为实验性，版本仍为 0.x |
| Hive Metastore 4.1+ | Apache 项目 | 传统注册中心 | 内置 REST servlet，兼容存量 Hive | servlet 默认关闭，适合过渡 |

Polaris 在本机已安装。服务端镜像为 apache/polaris:1.9.0。

Unity Catalog OSS 与 Databricks 托管版同名。两者权限能力不同。ABAC、血缘与跨引擎行列策略只在托管版提供。

HMS 的 REST 端点要手动开启。存量 Hive 场景用它过渡，新项目不再以它作为首选。

## 三、云托管实现

| 实现 | 归属 | 接入方式 | 主要能力 | 主要边界 |
| --- | --- | --- | --- | --- |
| Snowflake Horizon | Snowflake | Iceberg REST 端点 | 行列策略、凭证下发、外部引擎读写 | 新客户由 Horizon 承接 Open Catalog |
| Databricks Unity Catalog | Databricks | Iceberg REST 端点 | ABAC、血缘、模型与文件治理 | 绑定 Databricks 生态 |
| AWS Glue Data Catalog | AWS | 区域 REST 端点 | IAM 与 Lake Formation，零运维 | 无凭证下发，无 UpdateTable，不能建 v3 表 |
| Cloudflare Basin Catalog | Cloudflare | R2 内置端点 | 托管压缩与快照过期 | 绑定 R2 |
| Google Lakehouse runtime catalog | Google Cloud | 托管 REST 端点 | 完整 Iceberg REST | 绑定 GCP |
| Microsoft OneLake | Microsoft | Fabric 内 REST 端点 | 与 Fabric 生态集成 | 只读 |

Glue 的 REST 端点有公开的能力缺口。它不做凭证下发，引擎仍要自带 IAM 凭证。

OneLake 只提供只读接入。需要写入的湖表不放在这条链路上。

## 四、选型判据

按场景选，不按热度选。

| 场景 | 首选 | 理由 |
| --- | --- | --- |
| 多引擎共享 Iceberg，自托管 | Polaris | 协议完整，权限模型中立 |
| 最小运维足迹，单二进制部署 | Lakekeeper | Rust 实现，依赖少 |
| 多个 HMS 或多源元数据要收敛 | Gravitino | 联邦能力是核心定位 |
| Delta 与 Iceberg 同目录治理 | Unity Catalog | 多格式与 AI 资产覆盖最广 |
| 多表原子提交与数据分支 | Nessie | 分支与标签是独有能力 |
| 全 AWS 栈，零运维 | AWS Glue | IAM 与 Lake Formation 原生 |
| 已有 Hive 存量集群 | HMS 4.1+ REST | 过渡成本最低 |

新增 Catalog 前先确认权限模型。REST 协议统一了表接口，没有统一权限导出格式。切换实现时，表文件不用搬，授权要重建。

## 五、本机结论

本机已装 Polaris。安装教程在 iceberg/rest_catalog/polaris/install/v1.9.0/standalone.md。基本使用在 iceberg/rest_catalog/polaris/基本使用.md。

当前落点如下。

| 项 | 取值 |
| --- | --- |
| 服务端 | Polaris 1.9.0，单容器 |
| Catalog API | http://polaris:8181/api/catalog |
| 管理端口 | 8182 |
| 持久化 | PostgreSQL，库 polaris_meta |
| 已建 Catalog | iceberg_catalog、iceberg_clickhouse_catalog、iceberg_doris_catalog |
| 客户端 | Flink、ClickHouse、Doris 走 REST |

本机 MinIO 没有 STS。Polaris 的凭证下发因此关闭，客户端设置 vended_credentials=false，并自带 MinIO 凭据。

当前不需要安装第二个实现。只有出现第四节的特定场景时，再按判据引入。

## 六、本篇小结

① REST Catalog 是协议，Polaris 是一个实现。

② 开源实现各有重心。Polaris 中立，Lakekeeper 轻，Gravitino 做联邦，Unity Catalog 管多格式，Nessie 做分支。

③ 云托管实现与各自生态绑定。Glue 有公开的能力缺口，OneLake 只读。

④ 协议统一了表接口，没有统一权限模型。切换实现时授权要重建。

⑤ 本机用 Polaris 1.9.0 加 PostgreSQL，三个 Catalog 均由它提供。
