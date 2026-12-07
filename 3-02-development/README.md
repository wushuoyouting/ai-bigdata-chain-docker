# 数据开发

> **一句话定位**：本目录覆盖 SQL 建模与数据转换工具。dbt 负责模型、测试与文档，Dinky 负责 Flink SQL 开发。

> **本文解决什么**：说明数据开发域的文章对应章节与目录分工。
>
> **适用谁**：需要管理 SQL 转换逻辑与作业开发流程的工程师。
>
> **读完能做什么**：区分 dbt 与 Dinky 的职责，进入对应目录练习。

![数据计算与加工层](../0-03-images/streaming/00.jpg)

---

## 一、文章对应章节

文章把 dbt 列入数据计算与加工层。dbt 用 SQL 完成转换、建模与测试。

| 能力 | 组件 |
| --- | --- |
| SQL 模型与测试 | dbt |
| Flink SQL 开发 | Dinky |
| 任务编排 | 由调度域承担 |

## 二、职责边界

dbt 编译 SQL 并运行测试。它不负责调度。Airflow 或 DolphinScheduler 负责按依赖触发。

Dinky 面向 Flink SQL 作业开发与运维。它不替代 Flink 引擎。

## 三、目录清单

| 目录 | 内容 |
| --- | --- |
| dbt | SQL 模型、测试与文档，四册草案 |
| dinky | Flink SQL 开发工具 |

## 四、本篇小结

① dbt 管 SQL 模型与测试。

② Dinky 管 Flink SQL 开发。

③ 调度由独立系统承担。

④ dbt 文档为草案。
