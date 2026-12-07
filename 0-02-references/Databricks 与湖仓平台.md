# Databricks 与湖仓平台

> **一句话结论**：EMR 是计算集群，Databricks 是分析平台，Delta Lake 是表格式，三者不在同一层。

> **本文解决什么**：讲清三者的分层关系、迁移改什么，以及 Databricks 与 Snowflake 的差异。
>
> **适用谁**：使用 AWS 数据栈，准备从 EMR 迁移或做平台选型的工程师。
>
> **读完能做什么**：判断迁移范围，区分平台、引擎与表格式的职责。

---

## 一、三者定位

| 名称 | 本质 | 解决什么 |
| --- | --- | --- |
| AWS EMR | 托管 Hadoop 与 Spark 集群 | 免运维集群，运行 Spark、Hive、Presto 作业 |
| Databricks | 统一分析平台 | Notebook、作业调度、自动扩缩、SQL 仓库、Unity Catalog 治理 |
| Delta Lake | 开源湖表格式 | 为对象存储上的 Parquet 增加事务、约束、版本回溯与 MERGE |

三者可以组合使用。Delta Lake 也能运行在 EMR 上。Databricks 把它作为默认表格式。

## 二、迁移改什么

从 EMR 迁到 Databricks，改动分布在五处。

| 范围 | 迁移前 | 迁移后 |
| --- | --- | --- |
| 计算 | EMR 集群 | Databricks 作业集群或 SQL 仓库 |
| 存储 | 对象存储上的 Hive 与 Parquet 目录 | 对象存储上的 Delta 表 |
| 代码 | Spark 作业与 SQL | 适配 SQL 方言与依赖库 |
| 调度 | EMR Step 与 Step Functions | Databricks Jobs |
| 元数据 | Hive Metastore | Unity Catalog 或外部 Metastore |

SQL 方言差异是常见改动点。部分查询需要改写函数与类型转换。

## 三、三个易混点

迁移不等于换云。Databricks on AWS 仍运行在用户自己的 AWS 账号内。数据仍放对象存储。

Databricks 不等于 Delta Lake。Delta Lake 是独立开源项目。Databricks 只是把它作为默认底座。

两边都运行 Spark。差异在托管程度、执行引擎与治理能力。Databricks 提供 Photon 引擎与统一 Catalog。

## 四、Spark 三项优化

三项技术作用在不同环节。收益叠加后，查询延迟才明显下降。

| 技术 | 归属 | 作用 | 生效阶段 |
| --- | --- | --- | --- |
| AQE | Spark | 按运行时统计调整执行计划 | 查询执行中 |
| Z-Ordering | Delta Lake | 聚簇相关列，跳过无关文件 | 数据扫描前 |
| Broadcast Join | Spark | 广播小表，避免大表 shuffle | Join 执行时 |

AQE 从 Spark 3.0 起支持。它按真实行数合并碎片分区，切换 Join 策略，拆分倾斜分区。

Z-Ordering 是 Delta Lake 的物理聚簇。数据按指定列排布，多维过滤只命中少数文件。

Broadcast Join 把小表发到各执行器。大表保持不动，省掉 shuffle 与排序开销。

协同链路分四步。

① Z-Ordering 减少扫描文件数，进入 Join 的数据量变小。

② AQE 读到过滤后的真实行数，判断小表达到广播条件。

③ AQE 把排序合并 Join 切换为 Broadcast Join。

④ Broadcast Join 消除大表 shuffle，网络与排序开销下降。

两条前提需要记住。Z-Ordering 要先执行聚簇命令，不会自动生效。广播受阈值控制，阈值参数为 spark.sql.autoBroadcastJoinThreshold。

## 五、Databricks 与 Snowflake

两者同属云数据平台。起点不同，能力重叠越来越多。

| 维度 | Databricks | Snowflake |
| --- | --- | --- |
| 起点 | Spark 与数据湖 | 云数仓 |
| 存储格式 | Delta Lake 开源格式 | 自有微分区格式 |
| 数据位置 | 客户对象存储桶 | 平台托管为主 |
| 主语言 | Python、Scala、SQL | SQL 为主 |
| 强项 | 工程处理、机器学习、流批一体 | 查询、报表、高并发 |
| 开放程度 | 开源格式，数据可迁移 | 专有格式，依赖平台 |
| 计费 | DBU 加云资源 | 信用点 |

关键差异是开放与专有。Databricks 把数据放客户桶内，使用开源格式。Snowflake 的数据留在平台内，格式专有。

工作负载也不同。Spark 作业与模型训练适合 Databricks。SQL 报表与即席查询适合 Snowflake。

两家都在趋同。Snowflake 支持 Iceberg 表与开放 Catalog。Databricks 推出 SQL 仓库与无服务器计算。

## 六、同类产品分层

同类产品分三层。平台、数仓与表格式职责不同。

| 类别 | 代表产品 | 核心定位 |
| --- | --- | --- |
| 湖仓一体平台 | Databricks、Snowflake、BigQuery、Redshift、Microsoft Fabric | 统一存储与计算，覆盖查询、分析与机器学习 |
| 云数仓 | Snowflake、Redshift、Synapse、ClickHouse Cloud | 结构化查询为主，高并发低运维 |
| 开源表格式 | Delta Lake、Iceberg、Hudi、Paimon | 定义湖上事务与版本管理 |

表格式不是完整平台。它只定义存储规范。平台负责计算、调度与治理。

## 七、本仓开源对应

| 云上角色 | 本仓组件 |
| --- | --- |
| 计算集群 | [Spark](../3-01-streaming/spark/)、[Flink](../3-01-streaming/flink/) |
| 湖表格式 | [Delta Lake](../4-01-table-formats/delta/)、[Paimon](../4-01-table-formats/paimon/)、[Iceberg](../4-01-table-formats/iceberg/) |
| 对象存储 | [MinIO](../1-02-object-storage/minio/) |
| 查询服务 | [Doris](../5-01-olap/doris/) |
| 调度 | [Airflow](../3-03-scheduling/airflow/)、[DolphinScheduler](../3-03-scheduling/dolphinscheduler/) |

本仓用开源组件复现同一条链路。换到云上时，分层与职责不变。

## 八、边界声明

本文只做概念层对照。文中不写版本、价格与性能数字。

云产品能力随地域与版本变化。选型时以云厂商官方文档为准。
