# Lance 本地实践文档

> 官方中文教程：暂无。官方文档：https://lance.org/

# Lance 多模态湖表格式

> **一句话结论**：Lance 是面向多模态 AI 的开放湖表格式。本仓以 Python 虚拟环境安装 pylance，在本地目录练习随机访问与向量检索。本文为草案，命令尚未实测。

> **本文解决什么**：说明 Lance 格式的定位、版本基线与目录约定。
>
> **适用谁**：想在本机验证多模态湖表与向量索引的工程师。
>
> **读完能做什么**：分清 Lance 格式与 LanceDB 产品，按教程安装并做最小读写。

---

## 一、组件定位

Lance 定义文件格式、表格式与 Catalog 规范。它面向图像、音频、文本与向量数据。

Lance 本体是库，不是常驻服务。本仓用 Python 包 pylance 调用。

| 项 | 取值 |
| --- | --- |
| 版本 | v15.0.0 |
| Python 包 | pylance |
| 导入名 | lance |
| 部署形态 | macOS 本地 Python 虚拟环境 |
| 数据目录 | 4-01-table-formats/lance/data |
| 对象存储 | 本地文件，后续可扩展到 MinIO |

命令从项目根目录执行。虚拟环境与样例数据不入库。

## 二、与既有组件的关系

| 组件 | 角色 | 与 Lance 的关系 |
| --- | --- | --- |
| Iceberg | 批式湖表 | 承接 ODS 到 ADS 的稳定事实层 |
| Paimon | 流式湖表 | 承接 CDC 与主键更新 |
| Lance | 多模态湖表 | 承接图片、向量与随机访问 |
| Milvus | 向量数据库 | 承接在线近似最近邻检索 |
| Doris | OLAP 引擎 | 承接 SQL 分析与 ANN 查询 |

Lance 格式不等于 LanceDB 产品。LanceDB 是基于 Lance 格式的数据库实现。本目录只学习格式与 Python API。

## 三、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | Lance 为何适合多模态与随机访问 |
| 安装教程-mac.md | 怎么在 macOS 安装 pylance |
| 基本使用.md | 怎么做格式转换、向量索引与版本读取 |

## 四、边界

Lance SDK 与文件格式分别版本化。写入时固定 data_storage_version，可避免新旧 SDK 对格式版本的解释差异。

本目录不部署 Lance REST Catalog。多引擎联邦与 Catalog 接入不在本轮范围。

本轮命令尚未实测。
