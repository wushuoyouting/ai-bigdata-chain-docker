> **如果本仓库对你有帮助，点 [Star](https://github.com/wushuoyouting/ai-bigdata-chain-docker/stargazers)、点 [Watch](https://github.com/wushuoyouting/ai-bigdata-chain-docker/watchers)、提 [Issue](https://github.com/wushuoyouting/ai-bigdata-chain-docker/issues) 支持本项目。**

# AI 大数据容器栈

> **一句话定位**：本仓库用 Docker 部署 AI 与大数据组件。面向个人电脑学习与验证。

> **本文解决什么**：给出组件导航、学习路径与维护约定。
>
> **适用谁**：在本机使用Docker学习实践AI和大数据组件的用户。
>
> **读完能做什么**：找到组件，按教程部署，按约定维护。

---

## 一、项目边界

本仓库不是生产方案。它面向本机学习与功能验证。

本仓库只介绍组件、Docker 安装、使用与相关原理。本机只做部分组件介绍。内容不面向具体项目或业务场景。

**轻量部署**：每个组件优先单容器。不引入多机编排。内存下限 16G。

**统一底座**：所有容器接入 whd-net。端口与 IP 统一分配。组件按服务名互访。

**文档分工**：基本原理讲取舍。安装教程带部署。基本使用讲操作。外部对接讲联动。

> 实测环境为 Docker Desktop。安装教程文件名带 -mac/win 后缀。数据目录与日志不进仓库。所有 .env 不入库，由 .env.example 复制填写，仅用于本机容器。

## 二、快速开始

① 安装 Docker Desktop。内存下限 16G。

② 克隆仓库并进入克隆目录。

```bash
git clone https://github.com/wushuoyouting/ai-bigdata-chain-docker.git
cd ai-bigdata-chain-docker
```

④ 创建共享网络。已有网络保留。

```bash
docker network inspect whd-net >/dev/null 2>&1 || \
  docker network create --driver bridge \
  --subnet 172.30.0.0/24 --gateway 172.30.0.1 whd-net
```

预期输出：whd-net 存在。子网为 172.30.0.0/24。

⑤ 按组件清单进入目标目录查看文档。执行命令前先回到仓库根。

```bash
cd "$(git rev-parse --show-toplevel)"
```

⑥ 按安装教程复核端口与目录占用，并按 code-wiki 分配表核对固定 IP。

⑦ 执行教程中的启动命令。

⑧ 按验收对照逐条核对。

## 三、组件清单

组件按功能域归入一级目录。目录名格式为段位-序号-名称。段位表达数据链路，序号表达域内顺序，名称表达功能域。

| 段位 | 含义 | 目录 |
| --- | --- | --- |
| 0 | 文档与资源 | 0-01-code-wiki、0-02-references、0-03-images |
| 1 | 底座与存储 | 1-01-hadoop、1-02-object-storage |
| 2 | 接入与集成 | 2-01-messaging、2-02-integration |
| 3 | 计算开发与调度 | 3-01-streaming、3-02-development、3-03-scheduling |
| 4 | 湖仓表格式 | 4-01-table-formats |
| 5 | 查询与展示 | 5-01-olap、5-02-bi |
| 6 | 治理 | 6-01-dg-meta、6-02-dg-dqc、6-03-dg-safe、6-04-dg-mdm |
| 7 | 向量与智能 | 7-01-vector、7-02-ai |

组件清单按段位排序。

| 功能域 | 目录 | 组件 |
| --- | --- | --- |
| 工程文档 | 0-01-code-wiki | [Wiki](0-01-code-wiki/README.md) |
| 选型参考 | 0-02-references | [stable-combinations](0-02-references/stable-combinations)、[向量检索选型](0-02-references/vector-search/向量检索选型.md)、[大数据架构模式](0-02-references/大数据架构模式.md)、[数仓分层](0-02-references/数仓分层.md)、[组件覆盖率](0-02-references/组件覆盖率.md)、[云厂商技术栈对照](0-02-references/云厂商技术栈对照.md)、[Databricks 与湖仓平台](0-02-references/Databricks%20与湖仓平台.md)、[商业平台产品对比](0-02-references/商业平台产品对比.md)、[主数据产品与组件](0-02-references/主数据产品与组件.md) |
| 图片资源 | 0-03-images | [图片清单](0-03-images/README.md) |
| 分布式底座 | 1-01-hadoop | [hdfs](1-01-hadoop/hdfs) |
| 数据源 | 0-02-references | MySQL、PostgreSQL、Oracle、MongoDB、Redis |
| 对象存储 | 1-02-object-storage | [minio](1-02-object-storage/minio)、[garage](1-02-object-storage/garage)、[seaweedfs](1-02-object-storage/seaweedfs)、[rustfs](1-02-object-storage/rustfs)、Amazon S3、阿里云 OSS、Azure Blob Storage、Google Cloud Storage、HBase、Cassandra |
| 消息总线 | 2-01-messaging | [kafka](2-01-messaging/kafka)、[flume](2-01-messaging/flume)、[pulsar](2-01-messaging/pulsar)、[rocketmq](2-01-messaging/rocketmq) |
| 数据集成 | 2-02-integration | [seatunnel](2-02-integration/seatunnel)、[filebeat](2-02-integration/filebeat)、[fluentd](2-02-integration/fluentd)、Fluent Bit、Logstash、DataX、Sqoop、Flink CDC、Debezium、Canal、Airbyte、NiFi、Kafka Connect |
| 流计算 | 3-01-streaming | [flink](3-01-streaming/flink)、[fluss](3-01-streaming/fluss)、[spark](3-01-streaming/spark)、MapReduce、Kafka Streams |
| 数据开发 | 3-02-development | [dinky](3-02-development/dinky)、[dbt](3-02-development/dbt) |
| 调度编排 | 3-03-scheduling | [dolphinscheduler](3-03-scheduling/dolphinscheduler)、[airflow](3-03-scheduling/airflow)、Dagster、Prefect |
| 湖仓表格式 | 4-01-table-formats | [paimon](4-01-table-formats/paimon)、[iceberg](4-01-table-formats/iceberg)、[hudi](4-01-table-formats/hudi)、[delta](4-01-table-formats/delta)、[lance](4-01-table-formats/lance) |
| 分析查询 | 5-01-olap | [doris](5-01-olap/doris)、[starrocks](5-01-olap/starrocks)、[clickhouse](5-01-olap/clickhouse)、[hive](5-01-olap/hive)、[trino](5-01-olap/trino)、[prestodb](5-01-olap/prestodb)、[impala](5-01-olap/impala)、[elasticsearch](5-01-olap/elasticsearch)、[opensearch](5-01-olap/opensearch)、[duckdb](5-01-olap/duckdb) |
| 可视化 | 5-02-bi | [superset](5-02-bi/superset)、[metabase](5-02-bi/metabase)、Power BI、Tableau、FineBI、Looker |
| 元数据管理 | 6-01-dg-meta | [atlas](6-01-dg-meta/atlas)、[datahub](6-01-dg-meta/datahub)、[openlineage](6-01-dg-meta/openlineage)、[openmetadata](6-01-dg-meta/openmetadata) |
| 数据质量 | 6-02-dg-dqc | Great Expectations、Soda |
| 安全管理 | 6-03-dg-safe | Ranger、Kerberos |
| 主数据管理 | 6-04-dg-mdm | Pimcore、AtroCore、Zingg、Splink、qData、OpenRefine、GoldenMatch、miniMDM、fuyuko |
| 向量检索 | 7-01-vector | [milvus](7-01-vector/milvus)、[pgvector](7-01-vector/pgvector)、Qdrant、Weaviate、Chroma、Vespa、LanceDB |
| 智能工具 | 7-02-ai | [mineru](7-02-ai/mineru)、[ray](7-02-ai/ray)、[bge-m3](7-02-ai/bge-m3)、[clip](7-02-ai/clip)、[whisper](7-02-ai/whisper)、[pytorch](7-02-ai/pytorch)、[tensorflow](7-02-ai/tensorflow)、[mlflow](7-02-ai/mlflow)、[kubeflow](7-02-ai/kubeflow)、[spark-mllib](7-02-ai/spark-mllib) |
| 运维可观测 | ops | [yarn](ops/yarn)、[kubernetes](ops/kubernetes)、[zookeeper](ops/zookeeper)、[etcd](ops/etcd)、[prometheus](ops/prometheus)、[grafana](ops/grafana)、[opentelemetry](ops/opentelemetry) |

纯文本组件为只写参考或文档登记项，本仓未建目录。

运维可观测是登记域，暂无物理目录。

## 五、文档结构

组件根目录放职责文档与导航。

| 文档 | 回答什么 |
| --- | --- |
| README.md | 组件定位、基线、端口与目录 |
| 基本原理.md | 为什么这样设计 |
| 基本使用.md | 装完后怎么操作 |
| install | 怎么装、怎么验收 |

目录示意：

```text
5-01-olap/clickhouse/
├── README.md
├── 基本原理.md
├── 基本使用.md
└── install/
    └── v26.8/
        └── standalone.md
```

部分组件的文档还不完整。读者按目录内实际文件学习。

## 5.1 项目说明入口 code-wiki

[0-01-code-wiki/](0-01-code-wiki/) 是本仓库的全局说明目录，面向初次接触本仓库的用户与其 AI 助手。读完即可建立对整个项目的全局认知，不需要逐个组件翻文档。

| 文档 | 回答什么 |
| --- | --- |
| [0-01-code-wiki/README.md](0-01-code-wiki/README.md) | 索引、快速事实卡与阅读路径 |
| 01~08 八篇主文档 | 项目总览、整体架构、目录结构、关键脚本、依赖与端口、配置基线、运维手册、验收排障 |
| 各组件目录 README.md | 镜像、参数、初始化与验证，按功能域分散存放 |
| appendix/ | 自检脚本、地址回填表与历史交付物 |

与根 README 的分工：根 README 面向使用者，回答装什么、去哪装；code-wiki 面向全局认知，回答架构怎么连、规则是什么、出问题查哪里。code-wiki 内容随仓库演进定期更新，基线变更时同步提交。

## 六、维护约定

### 6.1 目录命名

一级目录名格式为段位-序号-名称，名称部分小写英文。组件子目录名统一小写英文。禁止大写字母与中文目录名。版本号用 v 加数字。形态名只用三种取值。standalone 表示单机。pseudo-cluster 表示伪集群。cluster 表示集群。

| 形态   | 实例数   | 机器数 | 用途                |
| ------ | -------- | ------ | ------------------- |
| 单机   | 一个进程 | 一台   | 功能验证与 SQL 调试 |
| 伪集群 | 多个进程 | 一台   | 验证多角色协作      |
| 集群   | 多个进程 | 多台   | 生产部署与容量测试  |

端口按形态分配。分配前用 lsof 查现有占用。固定 IP 的分配依据是 code-wiki 分配表，不查运行时网络。每种形态使用独立数据目录，目录名带形态后缀。

安装教程文件名以 -mac/win 结尾。正文写明 macOS/Windows 与 Docker Desktop。教程只记录本机安装教程/基本使用/基本原理。

### 6.2 固定 IP 分配

固定 IP 以 code-wiki 的 whd-net 分配表为唯一依据。分配表在 0-01-code-wiki/06-配置基线与例外.md 与 0-01-code-wiki/02-整体架构.md。

原因是本机不会同时启动全部容器。未启动的容器不出现在 docker network inspect 的输出里。按运行时结果取号会撞上已登记但停机的组件地址。

| 级别 | 规则 |
| --- | --- |
| 必须 | 安装前查 code-wiki 分配表，从最大已登记号顺延取最小空号 |
| 必须 | 先登记 code-wiki 的 06、02、05 三张表，再执行安装命令 |
| 必须 | 启动后用 docker network inspect 复核容器是否取得登记地址；不一致时按登记表处理 |
| 禁止 | 以 docker network inspect 的实时输出作为地址空闲判据 |
| 禁止 | 未登记就占用静态段地址 |

临时与调试容器使用 .100 至 .199 段。临时容器不登记。

### 6.3 教程结构

每篇安装教程固定六章。顺序等于操作顺序。

| 章节 | 内容 |
| --- | --- |
| 适用范围 | 版本、形态、操作系统、内存下限 |
| 安装前复核 | 端口查询命令、IP 取号与登记、目录避让关系 |
| 安装步骤 | 拉取镜像、建目录、写配置 |
| 启动与验证 | 启动命令与预期输出 |
| 验收对照 | 判据、检查方式、通过标准 |
| 故障速查 | 该形态特有的失败场景 |

安装命令写成独立代码块。整段命令可复制。镜像拉取命令单独成块。验收章放在配置步骤之后。参数表紧贴使用它的命令。

### 6.4 入库边界

开源排除由根目录 .gitignore 执行。

| 类别 | 典型路径 |
| --- | --- |
| 系统与工具目录 | .DS_Store、.codebuddy、.mimosa |
| Python 虚拟环境 | 7-02-ai/mineru/.mineru |
| 上游源码副本 | 4-01-table-formats/iceberg/iceberg、3-03-scheduling/dolphinscheduler/flink |
| 运行时数据 | 5-01-olap/doris/volumes、2-01-messaging/kafka/data、7-01-vector/milvus/volumes |
| 日志 | 所有 .log 文件 |
| 大依赖包与本地配置 | 所有 .jar、非 Doris 的 docker-compose.whd.yml |
| 本机凭据 | 所有 .env、dolphinscheduler.env |

### 6.5 写作基线

中文内容遵守写作统一规范。代码块外不用行内反引号。代码块外尖括号占位符转 HTML 实体。标题宽度小于十五个汉字。句长不超过三十字。一句只写一件事。同物全程同词。不写跨章节或跨文档的位置引用。文档正文的口令用占位符。个人学习项目的 .env 不入库，由 .env.example 复制填写。

### 6.6 提交约定

修改完成后提交并推送。一个任务对应一个提交。提交信息带模块前缀。文档与对应配置放同一提交。不同模块不混提。

提交前用 git status 核对暂存范围。确认没有把排除内容带进仓库。

更新 0-01-code-wiki 后运行 python3 scripts/sync-wiki.py，再提交。

## 七、支持本项目

本仓库面向个人学习场景。已有教程来自本机实测，新增组件为未实测草案。组件目录按六章教程结构持续补齐。

如果这个仓库帮你少走了弯路，欢迎点一个 Star。这是对作者最直接的反馈，也方便你从 GitHub 收藏列表再次找到它。

① 点 Star。打开仓库首页，点击右上角 Star 按钮。

② 点 Watch。选 Releases only，新组件与教程更新会发通知。

③ 提 Issue。教程没覆盖的部署问题，在 Issues 页写清环境与报错，作者据此修订教程。
