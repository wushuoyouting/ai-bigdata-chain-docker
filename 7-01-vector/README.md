# 向量检索

> **一句话定位**：本目录部署向量检索组件。容器只建 Milvus，PostgreSQL 向量能力复用宿主，不重复容器化。

> **本文解决什么**：给出向量域的组件导航、选型结论与复用形态。
>
> **适用谁**：在本机学习向量库的初学者。
>
> **读完能做什么**：按选型结论选择组件，进入对应目录按教程部署学习。

---

## 一、组件清单

| 组件 | 目录 | 部署形态 |
| --- | --- | --- |
| Milvus | [milvus](milvus) | standalone 两容器，对象存储复用 MinIO |
| pgvector | [pgvector](pgvector) | 宿主 PostgreSQL 扩展，无容器 |

## 二、选型对比

选型主线：学大数据架构选 Milvus，轻量与业务库融合选 pgvector，其余组件按需扩展。

| 组件 | 部署形态 | 内存占用 | 定位 | 本仓决策 |
| --- | --- | --- | --- | --- |
| Milvus | standalone，milvus 加 etcd 两个容器 | 高 | 大数据生态主流向量库，索引类型最全 | 首批安装 |
| pgvector | PostgreSQL 扩展，单库单进程 | 零增量 | 向量检索与业务 SQL 同库，事务完整 | 宿主已装 0.8.6，直接启用 |
| Qdrant | 单容器，Rust 实现 | 中 | 过滤能力强，部署简单 | 待扩展 |
| Weaviate | 单容器加向量化模块 | 中 | 内置向量化模块，GraphQL 接口 | 了解即可 |
| Chroma | 单容器或嵌入进程 | 低 | Python 原型首选，工程化能力弱 | 了解即可 |
| Elasticsearch | 多容器集群 | 高 | 全文检索附带向量能力 | 已有 OLAP 生态，不重复建 |
| Vespa | 多容器集群 | 高 | 生产级混合检索 | 了解即可 |
| LanceDB | 嵌入式，无服务进程 | 低 | 数据湖格式 Lance 的向量检索 | 了解即可 |
| Redis | 单容器，RediSearch 模块 | 低 | 缓存场景附带向量检索 | 了解即可 |

## 三、复用形态说明

### 3.1 Milvus 复用 MinIO

Milvus standalone 不再启动内置 MinIO 容器。向量数据本体写入 object-storage 目录下已运行的 minio 容器。

隔离关系：Milvus 数据写入专用桶 milvus，对象前缀为 milvus。既有桶 lakehouse、warehouse、test 不受影响。注意：删除 milvus 桶即删除全部向量数据。

### 3.2 pgvector 复用 PG

pgvector 是 PostgreSQL 的扩展，不是独立软件。宿主已装 PostgreSQL 14.20 与 pgvector 0.8.6，按库启用扩展即可使用，不启动容器。

## 四、嵌入模型位置

嵌入模型不属于向量库。BGE-M3、CLIP 与 Whisper 放在 ai 域，分别位于 7-02-ai/bge-m3、7-02-ai/clip 与 7-02-ai/whisper。

模型生成向量。向量检索由本域的 Milvus 与 pgvector 承担。Ray 位于 7-02-ai/ray，负责并发调度模型推理。

milvus 与 pgvector 的外部对接文档待补。新增模型目录为草案教程，命令尚未实测。读者按目录内实际文件学习。
