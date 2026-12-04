# 分析查询

> **一句话定位**：本目录覆盖 OLAP 与查询服务。Doris、StarRocks、ClickHouse 已落地，六种查询引擎为四册草案。

> **本文解决什么**：说明查询层的职责、组件分工与本仓落点。
>
> **适用谁**：需要做交互式分析与跨源查询的工程师。
>
> **读完能做什么**：区分分析数据库、分布式 SQL 引擎与搜索分析组件。

![OLTP 与 OLAP 区别](../images/oltp-and-olap.jpg)

![数据查询与服务层](../images/query-service-layer.jpg)

---

## 一、文章对应章节

文章把查询与服务层分为四类。

| 分类 | 代表组件 |
| --- | --- |
| 分析数据库 | Doris、StarRocks、ClickHouse |
| 分布式 SQL 引擎 | Trino、PrestoDB、Impala |
| 搜索分析 | Elasticsearch、OpenSearch |
| 嵌入式分析 | DuckDB |

OLTP 面向业务交易。OLAP 面向统计聚合。两者访问模式不同。

## 二、组件清单

| 目录 | 状态 |
| --- | --- |
| doris | 已有目录 |
| starrocks | 已有目录 |
| clickhouse | 已有目录 |
| trino | 四册草案 |
| prestodb | 四册草案 |
| impala | 四册草案 |
| elasticsearch | 四册草案 |
| opensearch | 四册草案 |
| duckdb | 四册草案 |

## 三、职责边界

Doris、StarRocks 与 ClickHouse 自带存储与查询能力。

Trino、PrestoDB 与 Impala 主要提供 SQL 查询能力。Elasticsearch 与 OpenSearch 主打全文检索。DuckDB 是进程内分析库。

## 四、本篇小结

① OLAP 与 OLTP 面向不同访问模式。

② 分析数据库自带存储。

③ 分布式 SQL 引擎主要做联邦查询。

④ 新增组件为草案。
