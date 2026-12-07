# Ray 本地实践文档

> 官方中文教程：暂无。官方文档：https://docs.ray.io/

# Ray 分布式计算

> **一句话结论**：Ray 把 Python 函数变成分布式 Task 与 Actor。本仓用本地虚拟环境安装 Ray，学习 Ray Core 与 Ray Data。本文为草案，命令尚未实测。

> **本文解决什么**：说明 Ray 的定位、版本基线与本仓部署形态。
>
> **适用谁**：想在本机验证并行任务与 AI 数据批处理的工程师。
>
> **读完能做什么**：用 Task 做并行计算，用 Ray Data 读写数据集。

---

## 一、组件定位

Ray 提供分布式执行框架。它不存业务数据，也不替代 OLAP 引擎。

本仓用单机 Head 模式。所有 Worker 由本机 Ray 进程拉起。

| 项 | 取值 |
| --- | --- |
| 版本 | 2.60.1 |
| Python 包 | ray[data] |
| 形态 | 本地虚拟环境，单机 Head |
| Dashboard | 默认不启用 |
| 数据目录 | /tmp/ray-data，不入库 |
| 虚拟环境 | 7-02-ai/ray/.venv |

## 二、在文章中的角色

文章把 Ray 定位为 AI 负载与嵌入工厂。

| 环节 | Ray 的职责 |
| --- | --- |
| CDC 入湖 | 不参与，交给 Flink |
| 批式加工 | 不参与，交给 Spark |
| 向量生成 | 并行调度模型推理 |
| 在线查询 | 不参与，交给 Doris 或 Milvus |
| 数据集处理 | Ray Data 做批量映射与写出 |

Ray 与模型目录 7-02-ai/bge-m3、7-02-ai/clip、7-02-ai/whisper 配合。模型负责推理，Ray 负责并行。

## 三、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | Task、Actor 与 Ray Data 的职责 |
| 安装教程-mac.md | 怎么在 macOS 安装 Ray |
| 基本使用.md | 怎么做并行任务与数据映射 |

## 四、边界

本轮不启动多机集群。Docker 容器不接入 Ray 集群。

Ray 与 Spark 都做分布式计算。Spark 强在 SQL 与 DataFrame。Ray 强在 Python 任务、GPU 调度与 AI 数据管道。

本轮命令尚未实测。
