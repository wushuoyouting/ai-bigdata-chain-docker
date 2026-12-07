# 数据采集与同步

> **一句话定位**：本目录按数据去向选采集器：Filebeat 采集日志进 Kafka 转 Doris，Fluentd 归档日志写对象存储，SeaTunnel 承接批量数据集成。

> **本文解决什么**：说明采集层的职责、组件参考与本仓落点。
>
> **适用谁**：需要把分散数据源接入湖仓的工程师。
>
> **读完能做什么**：理解全量与增量同步，知道本仓选择的采集工具。

![数据采集与同步层](../0-03-images/integration/00.jpg)

---

## 一、文章对应章节

文章把采集与同步层定义为把分散数据接入目标系统。

常见方式如下。

| 方式 | 含义 |
| --- | --- |
| 全量同步 | 读取并同步整张表 |
| 增量同步 | 只同步新增与变化数据 |
| CDC | 捕获数据库变更事件 |
| ETL | 抽取、转换、加载 |
| ELT | 抽取、加载、转换 |

## 二、组件参考表

| 组件 | 主要用途 | 本仓介绍 |
| --- | --- | --- |
| SeaTunnel | 批量与流式数据集成 | 已有目录 |
| Filebeat | 日志文件采集进 Kafka | 已建目录，链路经 Kafka 转 Doris |
| Fluentd | 日志归档写 S3 兼容存储 | 已建目录，链路写 MinIO |
| Fluent Bit | 日志采集与 Doris Stream Load | 只写参考 |
| Logstash | 日志处理与转发 | 只写参考 |
| DataX | 定时批量同步 | 只写参考 |
| Sqoop | 关系型数据库批量入仓 | 只写参考 |
| Flink CDC | 捕获数据库变化 | 只写参考 |
| Debezium | 捕获数据库变更事件 | 只写参考 |
| Canal | MySQL 变更订阅 | 只写参考 |
| Airbyte | 多数据源集成 | 只写参考 |
| Apache NiFi | 数据流管理 | 只写参考 |
| Kafka Connect | Kafka 外部系统连接 | 只写参考 |

## 三、按来源与处理方式的分工

| 数据来源 | 实时接入组件 | 离线接入组件 | 说明 |
| --- | --- | --- | --- |
| 业务表 Binlog | Debezium、Canal、Flink CDC | DataX、Sqoop | 表结构明确，变更走实时，整表走离线 |
| 日志文件 | Filebeat、Fluent Bit、Logstash | Fluentd | 半结构化文本，采集后归档或入仓 |
| 埋点事件 | Kafka、Flume | DataX | 事件先入消息总线，批量再入仓 |
| 文件与对象 | SeaTunnel、Flume | SeaTunnel、DataX | 结构化与非结构化文件均可入湖 |

多去向并存的形态是 Filebeat 采集进 Kafka，各消费端分别落 Doris、HDFS 与对象存储。Filebeat 无内置 Doris 输出，Doris 侧用 Routine Load 消费 topic。写对象存储用 Fluentd。

## 四、增量采集工具说明

Debezium 基于 Kafka Connect。它读取数据库日志，把变更写成事件写入 Kafka。它支持多类数据库，适合多源统一入 Kafka。

Canal 出自阿里，主要面向 MySQL Binlog。DataX 与 Sqoop 承担批量同步。Flink CDC 直连 Flink 作业。

Debezium 与 Canal 均未部署，只写参考。选型先看自有生态兼容性，再看社区活跃度与易用性。

## 五、本篇小结

① 采集层负责把数据接入目标系统。

② 全量、增量与 CDC 是三种常见方式。

③ 采集器按数据来源与处理方式分工。

④ SeaTunnel、Filebeat 与 Fluentd 已介绍，其余只写参考。
