> **如果本仓库对你有帮助，点 [Star](https://github.com/wushuoyouting/bigdata-docker-stack/stargazers)、点 [Watch](https://github.com/wushuoyouting/bigdata-docker-stack/watchers)、提 [Issue](https://github.com/wushuoyouting/bigdata-docker-stack/issues) 支持本项目。**

# 大数据容器栈

> **一句话定位**：本仓库用 Docker 部署大数据组件。面向个人电脑学习与验证。

> **本文解决什么**：给出组件导航、学习路径与维护约定。
>
> **适用谁**：在本机练习大数据组件的初学者。
>
> **读完能做什么**：找到组件，按教程部署，按约定维护。

---

## 一、项目边界

本仓库不是生产方案。它面向本机学习与功能验证。

**轻量部署**：每个组件优先单容器。不引入多机编排。内存下限 16G。

**统一底座**：所有容器接入 whd-net。端口与 IP 统一分配。组件按服务名互访。

**文档分工**：基本原理讲取舍。安装教程带部署。基本使用讲操作。外部对接讲联动。

> 实测环境为 Docker Desktop。安装教程文件名带 -mac/win 后缀。数据目录与日志不进仓库。所有 .env 随仓库发布，仅用于本机容器。

## 二、快速开始

① 安装 Docker Desktop。内存下限 16G。

```bash
git clone https://github.com/wushuoyouting/bigdata-docker-stack.git
cd bigdata-docker-stack
```

预期输出：终端进入项目根目录。

② 创建共享网络。已有网络保留。

```bash
docker network inspect whd-net >/dev/null 2>&1 || \
  docker network create --driver bridge \
  --subnet 172.30.0.0/24 --gateway 172.30.0.1 whd-net
```

预期输出：whd-net 存在。子网为 172.30.0.0/24。

③ 从组件清单进入目标目录。

④ 按安装教程复核端口与目录占用。

⑤ 执行教程中的启动命令。

⑥ 按教程的验收对照逐条核对。

## 三、组件清单

组件按功能域归入一级目录。一级目录名小写英文。

| 功能域 | 目录 | 组件 |
| --- | --- | --- |
| 对象存储 | object-storage | [minio](object-storage/minio)、[garage](object-storage/garage)、[seaweedfs](object-storage/seaweedfs)、[rustfs](object-storage/rustfs) |
| 消息总线 | messaging | [kafka](messaging/kafka)、[pulsar](messaging/pulsar)、[rocketmq](messaging/rocketmq) |
| 流计算 | streaming | [flink](streaming/flink)、[fluss](streaming/fluss)、[spark](streaming/spark) |
| 分析查询 | olap | [doris](olap/doris)、[starrocks](olap/starrocks)、[clickhouse](olap/clickhouse)、[trino](olap/trino)、[prestodb](olap/prestodb)、[impala](olap/impala)、[elasticsearch](olap/elasticsearch)、[opensearch](olap/opensearch)、[duckdb](olap/duckdb) |
| 可视化 | bi | [superset](bi/superset)、[metabase](bi/metabase) |
| 数据集成 | integration | [seatunnel](integration/seatunnel) |
| 数据开发 | development | [dinky](development/dinky)、[dbt](development/dbt) |
| 湖仓表格式 | table-formats | [paimon](table-formats/paimon)、[iceberg](table-formats/iceberg)、[hudi](table-formats/hudi)、[delta](table-formats/delta)、[lance](table-formats/lance) |
| 向量检索 | vector | [milvus](vector/milvus)、[pgvector](vector/pgvector) |
| 调度编排 | scheduling | [dolphinscheduler](scheduling/dolphinscheduler)、[airflow](scheduling/airflow) |
| 智能工具 | ai | [mineru](ai/mineru)、[ray](ai/ray)、[bge-m3](ai/bge-m3)、[clip](ai/clip)、[whisper](ai/whisper)、[pytorch](ai/pytorch)、[tensorflow](ai/tensorflow)、[mlflow](ai/mlflow)、[kubeflow](ai/kubeflow)、[spark-mllib](ai/spark-mllib) |
| 数据治理 | governance | [dg-meta](governance/dg-meta)、[dg-dqc](governance/dg-dqc)、[dg-safe](governance/dg-safe) |
| 运维可观测 | ops | [yarn](ops/yarn)、[kubernetes](ops/kubernetes)、[zookeeper](ops/zookeeper)、[etcd](ops/etcd)、[prometheus](ops/prometheus)、[grafana](ops/grafana)、[opentelemetry](ops/opentelemetry) |
| 图片资源 | images | [图片清单](images/README.md) |
| 选型参考 | references | [stable-combinations](references/stable-combinations)、[向量检索选型](references/vector-search/向量检索选型.md)、[大数据架构模式](references/大数据架构模式.md)、[数仓分层](references/数仓分层.md)、[组件覆盖率](references/组件覆盖率.md) |

garage、seaweedfs 的教程待补。hudi 与 delta 的教程待补。pgvector 为宿主 PostgreSQL 复用形态，不启动容器。新增组件为草案教程，命令尚未实测，正文逐篇标注。integration 只保留 SeaTunnel。streaming 只保留 Flink、Fluss 与 Spark。scheduling 只保留 DolphinScheduler 与 Airflow。未建目录的组件写进各域 README 的参考表。读者按目录内实际文件学习。

## 五、文档结构

组件根目录放职责文档与导航。ClickHouse 与 Iceberg 按版本分目录。目录名用 install。

| 文档 | 回答什么 |
| --- | --- |
| README.md | 组件定位、基线、端口与目录 |
| 基本原理.md | 为什么这样设计 |
| 安装教程-mac.md | 怎么装、怎么验收 |
| 基本使用.md | 装完后怎么操作 |
| 外部对接.md | 与其他组件怎么联动 |

目录示意。

```text
clickhouse/
├── README.md
├── 基本原理.md
├── 基本使用.md
└── install/
    └── v26.8/
        └── standalone.md
```

部分组件的文档还不完整。读者按目录内实际文件学习。

## 六、维护约定

### 6.1 目录命名

文件夹名统一小写英文。禁止大写字母与中文目录名。版本号用 v 加数字。形态名只用三种取值。standalone 表示单机。pseudo-cluster 表示伪集群。cluster 表示集群。

安装教程文件名以 -mac 结尾。正文写明 macOS 与 Docker Desktop。教程只记录本机安装流程。

### 6.2 教程结构

每篇安装教程固定六章。顺序等于操作顺序。

| 章节 | 内容 |
| --- | --- |
| 适用范围 | 版本、形态、操作系统、内存下限 |
| 安装前复核 | 端口查询命令、目录避让关系 |
| 安装步骤 | 拉取镜像、建目录、写配置 |
| 启动与验证 | 启动命令与预期输出 |
| 验收对照 | 判据、检查方式、通过标准 |
| 故障速查 | 该形态特有的失败场景 |

安装命令写成独立代码块。整段命令可复制。验收章放在配置步骤之后。参数表紧贴使用它的命令。

### 6.3 入库边界

开源排除由根目录 .gitignore 执行。

| 类别 | 典型路径 |
| --- | --- |
| 系统与工具目录 | .DS_Store、.codebuddy、.mimosa |
| Python 虚拟环境 | ai/mineru/.mineru |
| 上游源码副本 | table-formats/iceberg/iceberg、scheduling/dolphinscheduler/flink |
| 运行时数据 | olap/doris/volumes、messaging/kafka/data、vector/milvus/volumes |
| 日志 | 所有 .log 文件 |
| 大依赖包与本地配置 | 所有 .jar、非 Doris 的 docker-compose.whd.yml |
| 本机运维档案 | code-wiki |

所有 .env 与 .env.example 随仓库发布。口令值仅用于本机容器。文档正文用占位符。真值不写进 .md 文件。

Doris 保留六个空目录。前三个目录为 be、fe、data。后三个目录为 volumes、jar、jdbc_drivers。各目录用 .gitkeep 占位。目录内数据文件与 jar 排除。

Doris 编排文件随仓库发布。路径为 olap/doris/docker-compose.whd.yml。其他组件编排文件只在本地保留。code-wiki 只在本地保留。

### 6.4 写作基线

中文内容遵守写作统一规范。代码块外不用行内反引号。代码块外尖括号占位符转 HTML 实体。标题宽度小于十五个汉字。句长不超过三十字。一句只写一件事。同物全程同词。不写跨章节或跨文档的位置引用。文档正文的口令用占位符。个人学习项目的 .env 随仓库发布。

### 6.5 提交约定

修改完成后提交并推送。一个任务对应一个提交。提交信息带模块前缀。文档与对应配置放同一提交。不同模块不混提。

提交前用 git status 核对暂存范围。确认没有把排除内容带进仓库。

### 6.6 路径约定

所有命令从项目根目录执行。读者先执行 cd bigdata-docker-stack。

#### 6.6.1 $(pwd) 的含义

$(pwd) 是 shell 的命令替换。pwd 打印当前目录的绝对路径。外层 $() 把这段输出贴回命令。所以 $(pwd)/streaming/spark/events 等于当前目录拼上 /streaming/spark/events。

结果随当前目录变化。当前目录是仓库根时，路径正确。当前目录是 streaming/spark 时，路径变成 streaming/spark/streaming/spark/events，该目录不存在。

错误路径不一定立刻报错。Docker 遇到不存在的绑定挂载源时先建空目录，命令照常返回成功。事后看到 events 为空，数据其实写进了错误位置。删除容器后错误目录仍留在宿主上。

| 场景 | 写法 | 说明 |
| --- | --- | --- |
| 建目录、改权限、查看文件 | streaming/spark/events | 纯仓库相对路径，目录不存在会直接报错 |
| docker run 的挂载源 | "$(pwd)/streaming/spark/events" | 挂载源用宿主绝对路径，双引号防空格拆分 |
| 需要宿主绝对路径的代码块 | 首行执行 cd "$(git rev-parse --show-toplevel)" | 从任意子目录锚定回仓库根，后续 $(pwd) 才成立 |

示例。

```bash
cd "$(git rev-parse --show-toplevel)"

mkdir -p streaming/spark/{conf,jars,events,warehouse}
chmod 777 streaming/spark/events streaming/spark/warehouse

docker run -d --name spark \
  -v "$(pwd)/streaming/spark/events:/opt/spark/events" \
  -v "$(pwd)/streaming/spark/warehouse:/opt/spark/warehouse" \
  apache/spark:3.5.10
```

未安装 git 时，首行改成 cd 加克隆目录路径。

#### 6.6.2 写法边界

文档正文只写仓库相对路径。挂载源不用相对路径写。-v ./streaming/spark/events:/opt/spark/events 在本机 Docker 29 能挂载成功。当前目录不对时，Docker 同样静默建空目录，事后更难发现。

禁止写个人主目录下的绝对路径。仓库外路径写成占位符或 ~ 开头。安装教程引用写带 -mac 后缀的文件名。

## 七、形态定义

| 形态 | 实例数 | 机器数 | 用途 |
| --- | --- | --- | --- |
| 单机 | 一个进程 | 一台 | 功能验证与 SQL 调试 |
| 伪集群 | 多个进程 | 一台 | 验证多角色协作 |
| 集群 | 多个进程 | 多台 | 生产部署与容量测试 |

端口按形态分配。分配前查询现有占用。每种形态使用独立数据目录，目录名带形态后缀。

## 八、支持本项目

本仓库面向个人学习场景。已有教程来自本机实测，新增组件为未实测草案。组件目录按六章教程结构持续补齐。

如果这个仓库帮你少走了弯路，欢迎点一个 Star。这是对作者最直接的反馈，也方便你从 GitHub 收藏列表再次找到它。

① 点 Star。打开仓库首页，点击右上角 Star 按钮。

② 点 Watch。选 Releases only，新组件与教程更新会发通知。

③ 提 Issue。教程没覆盖的部署问题，在 Issues 页写清环境与报错，作者据此修订教程。
