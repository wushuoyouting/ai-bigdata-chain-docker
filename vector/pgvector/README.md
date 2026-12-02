# pgvector

> **一句话定位**：pgvector 是 PostgreSQL 的向量检索扩展。宿主已装，按库启用即用，不启动容器。

> **本文解决什么**：给出 pgvector 的部署基线与文档导航。
>
> **适用谁**：在宿主 PostgreSQL 上学习向量检索的初学者。
>
> **读完能做什么**：确认本机基线，进入启用教程或使用文档学习。

---

## 一、部署基线

| 项目 | 取值 |
| --- | --- |
| PostgreSQL | 14.20，Homebrew 安装 |
| pgvector 扩展 | 0.8.6，全局可用 |
| 形态 | 宿主进程，无容器 |
| 学习库 | vector_test |
| 端口 | PostgreSQL 默认 5432，本域不新增端口 |

## 二、形态说明

pgvector 不是独立软件，是随 PostgreSQL 加载的扩展。启用粒度是库级：扩展装在哪个库，哪个库获得向量类型与算子。

本机复用宿主 PostgreSQL 的依据：宿主进程已在运行，扩展包已安装，再起一个容器属于重复建设。学习数据统一放 vector_test 库，与 datapivot、dinky、dolphinscheduler 等既有库隔离。

容器栈内其他组件需要读写这个库时，从容器访问宿主 PostgreSQL 用 host.docker.internal:5432。

## 三、文档导航

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | 扩展机制、类型与算子、索引类型 |
| 安装教程-mac.md | 怎么启用、怎么验收 |
| 基本使用.md | 装完后怎么建表、插向量、做检索 |
