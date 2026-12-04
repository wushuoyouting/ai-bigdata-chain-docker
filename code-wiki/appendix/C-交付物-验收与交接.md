# 附录 C · 交付验收

> 来源：公共底座约束、安装手册、组件手册（完整收录）。本附录回答「装完要交什么、怎么判 PASS、之后交给项目什么」。

## 1. 必须交付

| 交付物 | 内容 | 位置 |
| --- | --- | --- |
| 三个新容器的启动参数 | 实际使用的 tag、端口、卷、环境变量名（**值用占位符**） | 本附录 §5.1 |
| 状态表 | 7 个项目逐项标「已就绪 / 待装」+ 验收结论 | 本附录 §4、§7 |
| 自检脚本 | B 组补上 minio / flink-jobmanager / flink-taskmanager / superset 四项检查 | [附录 A](A-自检脚本.md) |
| 回填表 | &lt;MINIO_AK&gt; / &lt;MINIO_SK&gt; / &lt;SUPERSET_SECRET_KEY&gt; / &lt;FE_PWD&gt; 等占位符的**含义与判据**（不写真值） | [附录 B](B-地址与账号回填表.md) |
| 网络全貌 | 第 7 节互联验证的输出结论 | [附录 D §6.3](D-原文完整映射与细则.md#63-网络全貌与分时启动) |

## 2. 验收表

- [ ] [附录 A](A-自检脚本.md) 自检脚本：A 组全 PASS、B 组全 PASS、**FAIL 合计: 0**
- [ ] docker network inspect whd-net 能看到全部常驻容器，IP 与 [06](../06-配置基线与例外.md) §2 分配表一致（.2 ~ .18），无冲突、无动态漂移
- [ ] 互联矩阵每一项通过（尤其 **BE → MinIO**）
- [ ] 三个新组件各自的验收判据全部通过
- [ ] stop/start 后数据卷、管理员、SECRET_KEY 均保留
- [ ] 所有默认口令已改，文档与仓库中**无任何真实凭据明文**
- [ ] 编排、配置、jar、数据卷都在 /Users/wenhuadong/docker/ 对应目录，项目仓库**零改动**
- [ ] **公共性检查**：没有任何桶 / 前缀 / 业务库 / 业务表 / Catalog / 数据源 / 作业 / 工作流 / 看板被创建

> 公共性检查是本次验收的特别项：它保证底座交出去时是「空的能力」，而不是「被某个项目预置过业务语义的环境」。

## 3. 三个后装组件的验收判据

### 3.1 MinIO

1. curl -fsS http://localhost:9000/minio/health/live 返回 200；
2. Console localhost:9001 可登录；
3. 同网络临时容器 nslookup minio 能解析；
4. **从 doris-be 容器内部**能连通 http://minio:9000（BE 是 S3 数据的实际下载方，必做）；
5. docker stop/start minio 后数据卷内容保留。

### 3.2 Flink

1. UI http://localhost:8081/overview 返回 JSON 且 taskmanagers ≥ 1、slots-total ≥ 2；
2. docker logs flink-taskmanager 有注册成功记录；
3. JM **与** TM 内都能看到 3 个 jar；
4. SQL Client 能启动并执行 SHOW CATALOGS，不报 No FileSystem for scheme "s3" / ClassNotFoundException；
5. 同网络临时容器能解析 minio / doris-fe / flink-jobmanager。

### 3.3 Superset

1. curl -fsS http://localhost:8088/healthcheck 返回 OK；
2. 管理员可登录首页；
3. docker exec superset sh -c 'getent hosts doris-fe' 能解析（证明已接入共享网络）；
4. import pymysql 成功；
5. docker stop/start superset 后管理员与 SECRET_KEY 仍有效（不必重新初始化）。

## 4. 项目状态

| 顺序 | 安装项目 | 当前状态 | 手册 / 实体位置 | 要求摘要 | 完成判据 |
| --- | --- | --- | --- | --- | --- |
| 0 | 共享网络 whd-net | 已完成 | 全局基线 | bridge、172.30.0.0/24、网关 .1；只建一次，不删不重建 | 子网正确，三个静态容器在网内 |
| 1 | 宿主机 PostgreSQL 14.20（DS 元数据库） | 已完成 | 宿主 /opt/homebrew/var/postgresql@14；库 dolphinscheduler | 不建库、不删库、不重跑初始化 SQL；容器侧只写 host.docker.internal:5432 | 64 张表、t_ds_version=3.4.3、owner root |
| 2 | Doris FE + BE | 已重装并运行 | doris/安装教程.md + docker-compose.whd.yml | FE .8 / BE .9 静态 IP；两份 conf 可写；name: doris | FE healthy、BE Alive=true、game_db 已建、读写冒烟通过 |
| 3 | DolphinScheduler 3.4.3 | 已安装并验收 | dolphinscheduler/README.md + conf/ | 外置宿主 PG；SPRING_SQL_INIT_MODE=never；JVM 限堆 2g；固定 .4 | UI 200、登录成功、四视角通过、重启后 64 张表保留 |
| 4 | MinIO | 已安装并验收 | minio/README.md、minio/.env、minio/data/ | 一条 docker run；9000 API / 9001 Console；不建桶 | 6.1 五条全 PASS；minio/data 仅 .minio.sys |
| 5 | Flink JM + TM + Paimon | 已安装并验收 | flink/README.md、flink/jars/、checkpoints/ | 两容器；3 个 jar 双边加载；必须开 checkpoint；fenodes 用 8030 | 6.2 五条全 PASS；作业数 0，checkpoints/ 空 |
| 6 | Superset | 已安装并验收 | superset/README.md、superset/.env、home/ | 固定 SECRET_KEY；三步初始化；确认 pymysql；不建数据源 | 6.3 五条全 PASS；dbs/dashboards/slices 均为 0 |

## 5. 组件地图

| 目录 | 组件 | 手册 | 编排 / 启动 | 配置 | 数据卷 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| doris/ | Doris FE + BE | README.md + 安装教程.md | docker-compose.whd.yml | conf/ | volumes/ | FE healthy、BE Alive、game_db 已建 |
| minio/ | MinIO | README.md + 安装教程.md | docker run | .env | data/ | 已安装并验收 |
| flink/ | Flink + Paimon connector | README.md + 安装教程.md | docker run ×2 | .env、jars/ | checkpoints/ | 已安装并验收；/opt/sql 未挂载，SQL 走 stdin |
| dolphinscheduler/ | DolphinScheduler | README.md + 安装教程.md | conf/docker-compose.whd.yml | conf/dolphinscheduler.env | volumes/ds/ | 已安装并验收；元数据在宿主 PG |
| superset/ | Superset | README.md + 安装教程.md | docker run | .env | home/ | 已安装并验收 |
| kafka/ | Kafka KRaft 单节点 | README.md + 基本操作.md | docker-compose.whd.yml | conf/ 为空，配置由环境变量注入 | data/ | 文档与编排就位，IP .11 静态指定，容器未启动 |
| starrocks/ | StarRocks 4.1.7 allin1 | README.md + 基本操作.md | docker run | conf/ | volumes/fe/meta、volumes/be/storage | 运行中，固定 IP .9（E-10），三视角连通已验 |

### 5.1 启动参数

| 容器 | 镜像 tag | 端口 | 卷 | 环境变量 / 附加参数 |
| --- | --- | --- | --- | --- |
| minio | minio/minio:RELEASE.2025-02-07T23-21-09Z | 9000 S3 API / 9001 Console | /Users/wenhuadong/docker/object-storage/minio/data:/data | MINIO_ROOT_USER=&lt;MINIO_AK&gt;、MINIO_ROOT_PASSWORD=&lt;MINIO_SK&gt，--ip 172.30.0.3；server /data --console-address ":9001"；--platform linux/amd64 |
| flink-jobmanager / flink-taskmanager | flink:1.20.5-java11 | JM 8081:8081；6123 仅容器内 RPC，不映射宿主 | 三个 jar 单文件 :ro 挂 /opt/flink/lib/；flink/checkpoints:/checkpoints | JOB_MANAGER_RPC_ADDRESS=flink-jobmanager、FLINK_PROPERTIES=<checkpoint / slots / 内存参数>；--ip（JM 172.30.0.14 / TM 172.30.0.15） |
| superset | apache/superset:4.1.4 | 8088 | superset/home:/app/superset_home | SUPERSET_SECRET_KEY=&lt;SUPERSET_SECRET_KEY&gt;、TALISMAN_ENABLED='False'；--ip 172.30.0.17 |
| starrocks | starrocks/allin1-ubuntu:4.1.7 | 19030/18030/18040 | 两份 conf 可写挂载；volumes/fe/meta、volumes/be/storage | GLOG_logtostderr=1；--ip 172.30.0.10、--hostname starrocks、--memory=8g、镜像自带 healthcheck |

> **jar 实测清单（六个）**：paimon-flink-1.20-1.3.1.jar（挂载源文件名 2.0.0，内容已收敛为 1.3.1）、flink-doris-connector-1.20-25.1.0.jar、flink-s3-fs-hadoop-1.20.5.jar；项目链路补齐 paimon-s3-1.3.1.jar、hadoop-hdfs-client-3.3.4.jar、hadoop-mapreduce-client-core-3.3.4.jar（E-08）。MinIO 与 Superset 的平台例外已登记。

## 6. 项目交接

**触发条件**：全部 PASS。下一阶段不在安装范围，由后续环节按具体项目执行；本附录只登记将注入的内容，不展开做法、不写具体值：

| 类别 | 将注入的项目级内容 |
| --- | --- |
| 数据模拟 | 造数脚本、字段口径、样本与批量产物、质量校验断言 |
| 对象存储 | 项目桶、目录前缀、落湖文件与上传 |
| OLAP | 业务库、ODS/DWD/ADS 分层表与视图、导入任务、只读 Catalog |
| 计算 | Paimon Catalog、写回作业、湖仓对账 |
| 调度 | 数据源、项目、工作流、逐任务配置与依赖 |
| BI | 数据源连接、数据集 SQL、四张看板 |

**边界重申**：这些注入动作只改项目仓库与组件内的业务数据，**不改公共层的网络、别名、端口、编排、账号基线**；公共底座保持项目无关，可供后续任意项目复用。

## 7. 回填快照

> 以下为项目阶段状态，**不改变公共层安装结论**：

- 开工验收八道闸门全绿（PASS 8 / 8）；
- 项目侧已完成：造数落湖 → S3 Load 入仓 → DWD/ADS 建模 → Flink 写回 Paimon → Doris 只读回查 → 06_check.sql 全量断言；
- 湖仓对账：31 = 31；
- 期间补了 3 个 Flink jar（E-08），并校准了 Doris 4.1.x 的 Catalog 属性名；
- 公共层 whd-net、别名、端口、编排与账号基线**均未改动**。
- 2026-11-21：IP 按用户指定顺序重排，常驻组件固定 .2 ~ .18；别名与端口未变。历史 2026-11-14 基线见 [06](../06-配置基线与例外.md) §2。

> 结论与逐项输出见项目仓库 prj/湖仓一体/08-开工验收与数据落地说明.md（不在本仓库）。
