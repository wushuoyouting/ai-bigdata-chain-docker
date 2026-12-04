# 图片资源清单

> **一句话结论**：本目录集中存放文档插图，按功能域分子目录，文件名用两位编号。Markdown 通过相对路径引用图片。

> **本文解决什么**：说明图片来源、目录结构、编号含义与使用文档。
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
| 编号规则 | 各目录内从 0 开始顺延，两位数字 |

图片按文章出现顺序抓取。原文水印与内容保持原样。图片只用于本仓学习文档，不修改图片内容。

## 二、目录结构

```text
images/
├── references/     # 架构模式与总览图：00~10
├── integration/    # 数据采集与同步：00
├── messaging/      # 消息总线：00
├── object-storage/ # 存储与数据湖：00
├── streaming/      # 流计算：00~02
├── olap/           # 分析查询：00~01
├── bi/             # 可视化：00
├── scheduling/     # 调度：00
├── governance/     # 治理：00
├── ops/            # 运维可观测：00
└── ai/             # 智能工具：00
```

## 三、图片清单

| 编号 | 文件 | 内容 | 使用文档 |
| --- | --- | --- | --- |
| 00 | references/00.jpg | 文章封面图 | references/大数据架构模式.md |
| 01 | references/01.jpg | 实时销售大屏链路 | references/大数据架构模式.md |
| 02 | references/02.jpg | 大数据技术架构总览 | references/大数据架构模式.md、references/组件覆盖率.md |
| 03 | references/03.jpg | 数据源层 | references/组件覆盖率.md |
| 04 | references/04.jpg | 四种架构总览 | references/大数据架构模式.md |
| 05 | references/05.jpg | 离线数仓架构 | references/大数据架构模式.md |
| 06 | references/06.jpg | 实时数据架构 | references/大数据架构模式.md |
| 07 | references/07.jpg | 湖仓一体架构 | references/大数据架构模式.md |
| 08 | references/08.jpg | 云原生数仓架构 | references/大数据架构模式.md |
| 09 | references/09.jpg | ODS、DWD、DWS、ADS、DIM 分层 | references/数仓分层.md |
| 10 | references/10.jpg | 完整技术架构汇总 | references/大数据架构模式.md |
| 00 | integration/00.jpg | 数据采集与同步层 | integration/README.md |
| 00 | messaging/00.jpg | Kafka 概念 | messaging/README.md |
| 00 | object-storage/00.jpg | 存储与数据湖层 | object-storage/README.md、table-formats/README.md、table-formats/总介绍.md |
| 00 | streaming/00.jpg | 数据计算与加工层 | streaming/README.md、development/README.md |
| 01 | streaming/01.jpg | Spark 与 Flink 分工 | streaming/README.md |
| 02 | streaming/02.jpg | 流计算关键概念 | streaming/README.md |
| 00 | olap/00.jpg | OLTP 与 OLAP 区别 | olap/README.md |
| 01 | olap/01.jpg | 数据查询与服务层 | olap/README.md |
| 00 | bi/00.jpg | 数据应用与可视化层 | bi/README.md |
| 00 | scheduling/00.jpg | 工作流调度 | scheduling/README.md |
| 00 | governance/00.jpg | 元数据、质量与安全 | governance/README.md、governance/dg-dqc/README.md、governance/dg-safe/README.md |
| 00 | ops/00.jpg | 资源管理与可观测 | ops/README.md |
| 00 | ai/00.jpg | AI 与机器学习 | ai/README.md |

## 四、引用规则

Markdown 图片使用相对路径。路径中的域目录与编号对齐本清单。

| 文档位置 | 引用形式 |
| --- | --- |
| 一级域 README | ../images/&lt;域目录&gt;/&lt;编号&gt;.jpg |
| references 下文档 | ../images/references/&lt;编号&gt;.jpg |
| 二级组件文档 | ../../images/&lt;域目录&gt;/&lt;编号&gt;.jpg |
| 根目录文档 | images/&lt;域目录&gt;/&lt;编号&gt;.jpg |

不写个人绝对路径。不写微信原图地址。不写 data URI。GitHub 徽章外链保持原样。

## 五、新增图片

① 确定归属域，域目录名与仓库一级目录同名。

② 编号从 0 开始，顺延本目录现有最大号，两位数字命名。

③ 在本清单表补一行，写明目录、编号、内容与使用文档。

④ 文档按第四节规则写相对路径。

## 六、本篇小结

① 图片按功能域分子目录，文件名用两位编号。

② 各目录内编号从 0 开始顺延，追溯以本清单为准。

③ 文档按相对路径引用图片。
