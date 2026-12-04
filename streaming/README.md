# 数据计算

> **一句话定位**：本目录只保留 Flink、Fluss 与 Spark。Hive、MapReduce 与 Kafka Streams 只写参考，不建目录。

> **本文解决什么**：说明计算层的职责、批流分工与本仓落点。
>
> **适用谁**：需要做批处理与流处理的工程师。
>
> **读完能做什么**：理解 Spark 与 Flink 的分工，按目录进入练习。

![数据计算与加工层](../images/compute-layer.jpg)

![Spark 与 Flink 分工](../images/spark-and-flink.jpg)

![流计算关键概念](../images/compute-concepts.jpg)

---

## 一、文章对应章节

文章把计算与加工层定义为把原始数据变成可用数据。

| 方式 | 特点 |
| --- | --- |
| 批处理 | 积累一段时间后集中计算 |
| 流处理 | 数据持续产生并持续处理 |

Flink 以有状态流处理见长。Spark 广泛用于大规模批处理与 SQL。

## 二、组件清单

| 目录 | 状态 |
| --- | --- |
| flink | 已有目录 |
| fluss | 已有目录 |
| spark | 已有目录 |

## 三、参考组件

| 组件 | 用途 | 本机处理 |
| --- | --- | --- |
| Hive | 数仓 SQL 与表管理 | 只写参考 |
| MapReduce | 传统批处理 | 只写参考 |
| Kafka Streams | Kafka 生态流处理库 | 只写参考 |

## 四、常见概念

DAG 表示计算依赖。Task 是具体计算步骤。并行度决定任务并发程度。

Shuffle 负责重新分发数据。State 保存流计算中间状态。Checkpoint 做故障恢复快照。Watermark 表示事件时间进度。

## 五、本篇小结

① 计算层负责清洗、关联与汇总。

② Spark 偏批处理，Flink 偏流处理。

③ 本目录只保留三个组件。

④ 其他计算组件只写参考。
