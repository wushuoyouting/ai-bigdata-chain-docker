# 图片资源清单

> **一句话结论**：本目录集中存放文档插图。Markdown 通过相对路径引用图片，不再使用个人本机路径或微信原图地址。

> **本文解决什么**：说明图片来源、顺序、文件名与使用文档。
>
> **适用谁**：维护本仓库 Markdown 文档的贡献者。
>
> **读完能做什么**：找到图片文件，按相对路径插入文档，追溯文章来源。

---

## 一、图片来源

| 项 | 取值 |
| --- | --- |
| 来源文章 | 一文看懂大数据技术架构 |
| 作者 | 阿甘兄 |
| 原文链接 | https://mp.weixin.qq.com/s/1EyI4B0SZzfqdpqgIxcaKQ |
| 发布时间 | 2026-11-06 |
| 抓取日期 | 2026-12-03 |
| 图片数量 | 24 |
| 文件格式 | JPEG |
| 命名方式 | 小写英文加连字符 |

图片按文章出现顺序抓取。原文水印与内容保持原样。图片只用于本仓学习文档，不修改图片内容。

## 二、图片清单

| 顺序 | 文件 | 内容 | 使用文档 |
| --- | --- | --- | --- |
| 01 | article-cover.jpg | 文章封面图 | references/大数据架构模式.md |
| 02 | realtime-dashboard-chain.jpg | 实时销售大屏链路 | references/大数据架构模式.md |
| 03 | bigdata-architecture-overview.jpg | 大数据技术架构总览 | references/大数据架构模式.md、references/组件覆盖率.md |
| 04 | data-source-layer.jpg | 数据源层 | references/组件覆盖率.md |
| 05 | data-integration-layer.jpg | 数据采集与同步层 | integration/README.md |
| 06 | kafka-concepts.jpg | Kafka 概念 | messaging/README.md |
| 07 | storage-and-lakehouse.jpg | 存储与数据湖层 | object-storage/README.md、table-formats/总介绍.md |
| 08 | compute-layer.jpg | 数据计算与加工层 | streaming/README.md |
| 09 | spark-and-flink.jpg | Spark 与 Flink 分工 | streaming/README.md |
| 10 | compute-concepts.jpg | 流计算关键概念 | streaming/README.md |
| 11 | oltp-and-olap.jpg | OLTP 与 OLAP 区别 | olap/README.md |
| 12 | query-service-layer.jpg | 数据查询与服务层 | olap/README.md |
| 13 | visualization-layer.jpg | 数据应用与可视化层 | bi/README.md |
| 14 | workflow-scheduling.jpg | 工作流调度 | scheduling/README.md |
| 15 | governance-quality-security.jpg | 元数据、质量与安全 | governance/README.md |
| 16 | ops-and-observability.jpg | 资源管理与可观测 | ops/README.md |
| 17 | ai-machine-learning.jpg | AI 与机器学习 | ai/README.md |
| 18 | four-architecture-patterns.jpg | 四种架构总览 | references/大数据架构模式.md |
| 19 | architecture-offline.jpg | 离线数仓架构 | references/大数据架构模式.md |
| 20 | architecture-realtime.jpg | 实时数据架构 | references/大数据架构模式.md |
| 21 | architecture-lakehouse.jpg | 湖仓一体架构 | references/大数据架构模式.md |
| 22 | architecture-cloud-native.jpg | 云原生数仓架构 | references/大数据架构模式.md |
| 23 | warehouse-layers.jpg | ODS、DWD、DWS、ADS、DIM 分层 | references/数仓分层.md |
| 24 | full-architecture-summary.jpg | 完整技术架构汇总 | references/大数据架构模式.md |

## 三、引用规则

Markdown 图片使用相对路径。

| 文档位置 | 引用形式 |
| --- | --- |
| 根目录文档 | images/bigdata-architecture-overview.jpg |
| 一级域 README | ../images/bigdata-architecture-overview.jpg |
| references 下文档 | ../images/bigdata-architecture-overview.jpg |
| 二级组件文档 | ../../images/bigdata-architecture-overview.jpg |

不写个人绝对路径。不写微信原图地址。不写 data URI。GitHub 徽章外链保持原样。

## 四、本篇小结

① 图片统一放在 images 一级目录。

② 文件名按内容命名，不按作者本机目录命名。

③ 文档按相对路径引用图片。

④ 原文信息在本清单集中追溯。
