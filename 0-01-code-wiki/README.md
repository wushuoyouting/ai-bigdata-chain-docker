# Code Wiki

> 本目录是 ai-bigdata-chain-docker 仓库的**项目说明入口**：面向其他用户与其 AI 助手，快速建立对整个项目的全局认知。内容随仓库演进定期更新，并不入库到 GitHub。

## 1. 这套文档回答什么

| 问题 | 对应文档 |
| --- | --- |
| 这个仓库是做什么的？边界在哪？装了什么？ | [01-项目总览](01-项目总览.md) |
| 组件之间怎么连？数据怎么流？ | [02-整体架构](02-整体架构.md) |
| 每个目录、每份文件负责什么？ | [03-目录结构与模块职责](03-目录结构与模块职责.md) |
| entry_point.sh 里有哪些函数？配置项怎么读？SQL 脚本干什么？ | [04-关键脚本与函数说明](04-关键脚本与函数说明.md) |
| 谁依赖谁？端口、IP、别名、地址怎么写？ | [05-依赖关系与网络端口](05-依赖关系与网络端口.md) |
| 必须遵守哪些规则？哪些是登记过的例外？ | [06-配置基线与例外](06-配置基线与例外.md) |
| 怎么装、怎么起停、怎么重来、怎么省内存？ | [07-运行与运维手册](07-运行与运维手册.md) |
| 怎么判验收通过？出问题先查哪里？ | [08-验收与排障FAQ](08-验收与排障FAQ.md) |
| 单个组件的细节（镜像、参数、初始化、验证） | [components/](components/) 下 8 篇；对象存储四套组件见仓库 1-02-object-storage/ |
| 完整自检脚本（A/B/C 三组） | [appendix/A-自检脚本](appendix/A-自检脚本.md) |
| 地址与账号占位符回填表 | [appendix/B-地址与账号回填表](appendix/B-地址与账号回填表.md) |
| 交付物、验收与交接 | [appendix/C-交付物-验收与交接](appendix/C-交付物-验收与交接.md) |
| 历史原文逐节映射、例外原文、手册模板 | [appendix/D-原文完整映射与细则](appendix/D-原文完整映射与细则.md) |

## 2. 快速事实卡

| 项 | 值 |
| --- | --- |
| 仓库性质 | 个人电脑 AI 与大数据容器学习仓库，开源在 GitHub：wushuoyouting/ai-bigdata-chain-docker |
| 仓库组织 | 组件按功能域归入一级目录，目录名为段位-序号-名称 |
| 功能域 | object-storage、messaging、streaming、olap、bi、integration、development、table-formats、hadoop、vector、scheduling、ai、governance、ops、references |
| 目标平台 | macOS arm64 + Docker Desktop，内存下限 16G |
| 唯一共享网络 | whd-net，bridge，172.30.0.0/24，网关 172.30.0.1 |
| 固定 IP | 常驻组件静态固定，已登记到 .27（ClickHouse .20、Spark .21、RustFS .22、SeaweedFS .23、Garage .24、Hadoop .25、Hive .26/.27），新组件从 .28 起顺延取号（基线见 06） |
| Milvus 例外 | milvus-standalone 与 milvus-etcd 为动态分配，未固定 IP |
| 版本策略 | 固定 release tag，不用 latest；.env.example 不入库，.env 不入库 |
| 凭据策略 | 文档一律占位符；.env 内为学习用真实值，仅限本机容器使用 |
| 入库边界 | 运行时数据、日志、jar、上游源码副本不入库，由根 .gitignore 执行 |
| 历史验收基线 | 自检脚本 A/B/C 组全 PASS，FAIL 合计: 0（2026-11 交付时点） |

## 3. 对象存储入口

四套组件共用 whd-net。
容器内写服务名与容器内端口。
宿主访问写 localhost 与宿主端口。

| 组件 | 容器 S3 endpoint | 宿主 S3 endpoint | 管理入口 |
| --- | --- | --- | --- |
| MinIO | http://minio:9000 | http://localhost:9000 | Console 9001 |
| RustFS | http://rustfs:9000 | http://localhost:19000 | 控制台 19001 |
| SeaweedFS | http://seaweedfs:8333 | http://localhost:18330 | master 18331 / volume 18333 / filer 18335 / Admin UI 18336 |
| Garage | http://garage:3900 | http://localhost:19390 | Admin UI 19393 |

SeaweedFS 的 WebDAV 7333 与 Iceberg REST 8181 不映射宿主。

每套组件目录按四册组织。
四册为 README.md、基本原理.md、安装教程-mac.md、基本使用.md。
README.md 说明定位、基线与目录。
基本原理.md 说明服务模型与兼容边界。
安装教程-mac.md 说明 macOS 安装与验收。
基本使用.md 说明入口、脚本、Web、组件接入、对象操作、迁移备份与验收。

## 4. 阅读路径

**第一次接手（推荐）**

1. [01-项目总览](01-项目总览.md) → 明确仓库定位、功能域与设计约束；
2. [02-整体架构](02-整体架构.md) → 建立网络与数据流全局图；
3. [05-依赖关系与网络端口](05-依赖关系与网络端口.md) → 记住三套地址判据；
4. [07-运行与运维手册](07-运行与运维手册.md) → 按顺序把底座起起来；
5. [08-验收与排障FAQ](08-验收与排障FAQ.md) → 逐闸门验收。

**排障时**

- 先看 [08-验收与排障FAQ](08-验收与排障FAQ.md) 的跨组件踩坑表；
- 再看对应 [components/](components/) 文档的「排障要点」；
- 涉及规则冲突时回 [06-配置基线与例外](06-配置基线与例外.md)。

**改配置时**

- 必读 [06-配置基线与例外](06-配置基线与例外.md) 的「变更流程」；
- 同步修改 [04-关键脚本与函数说明](04-关键脚本与函数说明.md) 中列出的五处网段对齐点。

## 5. 最短可用命令

命令从仓库根目录执行。$(pwd) 即克隆目录。

```bash
# 1) 共享网络（只建一次，已存在不要重建）
docker network inspect whd-net >/dev/null 2>&1 || \
  docker network create --driver bridge \
    --subnet 172.30.0.0/24 --gateway 172.30.0.1 whd-net

# 2) Doris（Compose）
docker compose -f $(pwd)/5-01-olap/doris/docker-compose.whd.yml up -d

# 3) DolphinScheduler（Compose，连宿主 PG）
docker compose -f $(pwd)/3-03-scheduling/dolphinscheduler/conf/docker-compose.whd.yml up -d

# 4) 其余组件为独立 docker run，命令见各组件安装教程-mac.md

# 5) 看网络全貌
docker network inspect whd-net \
  --format '{{range .Containers}}{{.Name}} | {{.IPv4Address}}{{println}}{{end}}'
```

## 6. 文档维护约定

- 本 Wiki 与根目录 [README.md](../README.md) 同步演进：根 README 面向使用者，本 Wiki 面向全局认知与规则查询。
- 修改端口、IP、网络名、Compose 项目名时，必须同时更新本 Wiki 的 02/05/06 三篇，避免口径分叉。
- **标题规范**：各级标题保持简洁、单行不换行（按全角宽度折算小于 15 个汉字，宽度 <30）；限定条件、文件名、日期等细节放正文或表格，不写进标题。
- Wiki 内所有口令一律使用 &lt;FE_PWD&gt;、&lt;MINIO_AK&gt; 一类占位符；**禁止写入真实凭据**。
- 每次结构或基线变更后，连同根 README 一并提交并推送 GitHub。

## 7. 目录

```text
0-01-code-wiki/
├── README.md                       # 本文件：索引与快速开始
├── 01-项目总览.md
├── 02-整体架构.md
├── 03-目录结构与模块职责.md
├── 04-关键脚本与函数说明.md
├── 05-依赖关系与网络端口.md
├── 06-配置基线与例外.md
├── 07-运行与运维手册.md
├── 08-验收与排障FAQ.md
├── components/                     # 组件索引；对象存储见仓库 1-02-object-storage/
│   ├── doris.md
│   ├── dolphinscheduler.md
│   ├── minio.md
│   ├── rustfs.md
│   ├── flink.md
│   ├── superset.md
│   ├── kafka.md
│   └── starrocks.md
└── appendix/                       # 历史交付与原文级完整信息
    ├── README.md
    ├── A-自检脚本.md
    ├── B-地址与账号回填表.md
    ├── C-交付物-验收与交接.md
    └── D-原文完整映射与细则.md
```

## 5. Wiki 发布

本目录同步发布到 GitHub Wiki。

更新任一文件后执行：

```bash
python3 scripts/sync-wiki.py
```

脚本会把 README 转为 Home 页，扁平化子目录页面，生成侧边栏并推送。
脚本先把 Wiki 仓库克隆到临时目录，不污染工作树。
