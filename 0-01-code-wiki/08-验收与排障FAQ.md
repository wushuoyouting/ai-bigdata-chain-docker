# 08 · 验收与排障 FAQ

## 1. 验收总原则

> 完整交付物清单、9.2 验收表、三组件五条判据与交接内容见 [附录 C](appendix/C-交付物-验收与交接.md)；完整自检脚本见 [附录 A](appendix/A-自检脚本.md)。

| 原则 | 要求 |
| --- | --- |
| 全程只读 | 只做协议探测、DNS/端口检查、只读 SQL、docker inspect、ls |
| 不改基线 | 不为凑通过而改网络、别名、端口、编排、口令 |
| 不越界 | 不建库、桶、Catalog、数据源、作业、工作流、看板 |
| 无副作用 | 优先用宿主客户端与已有容器，不主动 docker pull |
| 失败即停 | 任一闸门 FAIL → 只出问题报告，不继续 |
| 证据 | 每项记录 PASS/FAIL 与可复核结论行，不贴凭据与大结果集 |

---

## 2. 八道验收闸门

### 闸门 1 · Doris

| 检查项 | 通过判据 |
| --- | --- |
| 本机协议连通 | SELECT 1 返回 1 |
| BE 注册 | SHOW BACKENDS 中 Alive=true |
| 跨容器解析与连通 | DS 容器能解析 doris-fe，TCP 9030 可达 |
| 口令校验 | root@% 不带口令应被拒，证明非空口令生效 |
| 鉴权差异 | admin@% 若仍免密，登记为待收口风险，不判本次 FAIL |
| 版本 | 实测 doris-4.1.1-rc01（协议报 5.7.99） |

```bash
MYSQL_PWD="$FE_PWD" mysql -h127.0.0.1 -P9030 -uroot \
  -e 'SELECT 1; SHOW DATABASES; SHOW BACKENDS;'
docker exec ds-standalone bash -c \
  'getent hosts doris-fe && echo > /dev/tcp/doris-fe/9030 && echo OK'
```

> curl localhost:9030 返回 000 是正常的——它不是 HTTP。

### 闸门 2 · BE

```bash
docker exec doris-be bash -c \
  'getent hosts minio && echo > /dev/tcp/minio/9000 && echo OK'
```

判据：解析出 172.30.0.3 且 9000 可达。**本机 curl localhost:9000 不能代替**。

### 闸门 3 · MinIO

| 检查项 | 判据 |
| --- | --- |
| S3 API | curl localhost:9000/minio/health/live 返回 200 |
| Console | curl localhost:9001 返回 200 |
| 公共性 | minio/data 仅有 .minio.sys，无业务桶 / 前缀 / 文件 |
| 持久化 | stop/start 后数据卷保留 |

### 闸门 4 · Flink

| 检查项 | 判据 |
| --- | --- |
| jar 齐备 | custom-jars 内 connector jar 已软链进 /opt/flink/lib，跳过历史版本 paimon 2.0.0 |
| 集群 | /overview 中 taskmanagers >= 1、slots-total >= 2 |
| checkpoint | execution.checkpointing.interval 已设置 |
| SQL Client | SHOW CATALOGS; 返回 default_catalog，无 No FileSystem for scheme "s3" / ClassNotFoundException |
| 版本 | 按官方矩阵人工复核 Doris 内置 Paimon / Flink connector / 表格式三者 |

```bash
printf 'SHOW CATALOGS;\nQUIT;\n' | \
  docker exec -i flink /opt/flink/bin/sql-client.sh embedded
```

### 闸门 5 · BI

```bash
curl -fsS http://localhost:8088/healthcheck          # OK
docker exec superset python -c 'import pymysql; print("ok")'
docker exec superset sh -c 'getent hosts doris-fe'
```

判据：healthcheck OK；pymysql 可导入；能解析 doris-fe；SUPERSET_SECRET_KEY 已固定；管理员可登录；无数据源 / 数据集 / 图表。

### 闸门 6 · DS 元数据

```bash
curl -fsS -o /dev/null -w '%{http_code}\n' \
  http://localhost:12345/dolphinscheduler/ui/login     # 200
psql -h 127.0.0.1 -U root -d dolphinscheduler \
  -c 'SELECT version FROM t_ds_version;'               # 3.4.3
psql -h 127.0.0.1 -U root -d dolphinscheduler -c '\dt' | wc -l   # 64 张表口径
```

判据：UI 200；t_ds_version=3.4.3；64 张表与默认 admin 仍在；通过 host.docker.internal:5432 连宿主 PG；数据源与工作流为空；未重跑初始化 SQL。

> DS 3.4.3 的工作流表名是 t_ds_workflow_definition、t_ds_task_definition，不是旧版 t_ds_process_definition。

### 闸门 7 · 公共性

| 检查项 | 判据 |
| --- | --- |
| 对象存储 | 无业务桶 / 前缀 / 上传文件 |
| OLAP | 无新增业务库表；game_db 是重装阶段历史库，如实标注 |
| 计算 / BI / 调度 | 无 Catalog、作业、数据源、工作流、看板 |
| 文档口径 | 别名、端口、静态 IP、S3 参数基线、fenodes 无分叉 |
| 自检 | A 组全 PASS、B 组 7 容器全 PASS、FAIL 合计: 0 |
| 凭据 | 文档与项目侧无明文口令 / AK/SK / SECRET_KEY |

### 闸门 8 · 输入

判据：Python 3.9+；game_fields.json 为唯一字段口径源；sql/00~06 与 flink/*.sql 齐备且注明执行任务；样本 CSV 就位；造数脚本固定随机种子、规模可调、默认不带表头、列序严格对齐。

> 闸门 8 属于项目阶段输入准备，不是公共层安装的阻塞项。

---

## 3. 交付验收

- [ ] 自检脚本 A/B 组全 PASS，FAIL 合计: 0
- [ ] whd-net 能看到全部 7 个容器，.2/.3/.4 无漂移、无冲突
- [ ] 互联矩阵每项通过（尤其 **BE → MinIO**）
- [ ] 三个新组件各自验收判据全部通过
- [ ] stop/start 后数据卷、管理员、SECRET_KEY 均保留
- [ ] 所有默认口令已改，文档与仓库无真实凭据
- [ ] 编排、配置、jar、数据卷都在本仓库克隆目录内，业务项目仓库零改动
- [ ] **公共性检查**：未创建任何业务桶 / 库表 / Catalog / 数据源 / 作业 / 工作流 / 看板

---

## 4. 跨组件踩坑速查

| 现象 | 根因 | 处理 |
| --- | --- | --- |
| 容器之间 Unknown host / Connection refused | 落进默认 bridge，或没带 --network whd-net | 看网络成员；补网络参数 |
| 本机 curl 通、容器内不通 | 视角错了，localhost 在容器内指自己 | 按三套地址分别验证 |
| Doris FE 起不来 / 反复重启 | 子网不固定、priority_networks 失配；或 fe.conf 只读挂载 | 五处网段对齐；conf 改可写 |
| Invalid FE_SERVERS format | 第二段写了容器名 | 必须是点分十进制 IP |
| DS Exited(137) | 镜像默认 JVM -Xmx4g 吃满内存 | JAVA_OPTS 限到 2g |
| DS 重建后 FE 起不来 | DS 自动分配拿到 Doris FE 保留的地址 | DS 固定 .2 |
| DS 元数据丢失 | 用默认 H2，或重跑带 DROP TABLE 的 SQL | 外置宿主 PG + SPRING_SQL_INIT_MODE=never |
| 连 FE 报 Access denied | 误把 PG 的 trust 当成所有库都不校验 | 跨容器连接带 &lt;FE_PWD&gt; |
| SignatureDoesNotMatch / AccessDenied | S3 参数名混用，或 endpoint 写成 Console 口 / localhost | 按参数基线；MinIO endpoint 写 http://minio:9000 |
| 9000 与 9001 混用 | Console 口被当 S3 endpoint | S3 写 9000，Console 只给浏览器 |
| path-style 属性名写错 | Doris Load 用 use_path_style，Doris Paimon 与 Iceberg 用 s3.path-style-access | Flink Paimon 用 s3.path.style.access，不要互换 |
| Garage 报 AuthorizationHeaderMalformed | region 与 garage 不一致 | 显式写 region 为 garage；mc 会自动重试 |
| SeaweedFS 登录判断错 | 把 master UI 或 filer UI 当成受登录保护 | Admin UI 才登录；master 与 filer 无登录 |
| SeaweedFS volume 端口写错 | 混用容器端口 9340 与宿主端口 18333 | 容器内写 9340，宿主访问写 18333 |
| RustFS 控制台 curl 返回 S3 XML | 非浏览器请求从 19001 回落到 S3 | 用浏览器访问 19001，S3 API 用 19000 |
| Flink ClassNotFoundException / No FileSystem for scheme "s3" | jar 未软链进 lib，或漏 S3 支持 jar | 确认 custom-jars 挂载与启动脚本软链执行成功 |
| Flink 作业 RUNNING 但湖里没文件 | checkpoint 没开 | 设 execution.checkpointing.interval，等一个周期 |
| fenodes 连不上 | 写成 doris-fe:9030 | 用 8030（HTTP） |
| Superset 跳 HTTPS / 重启要重新登录 | Talisman 强制安全头；SECRET_KEY 未固定 | TALISMAN_ENABLED=False；固定密钥 |
| Superset 建数据集 500 No module named 'MySQLdb' | 驱动探测硬 import MySQLdb | 在挂载卷放 MySQLdb.py shim（E-07） |
| arm64 exec format error | 拉到 amd64 专属镜像 | --platform linux/amd64 或选 arm 镜像 |
| 删了容器数据还在 | 数据卷没删 | 只有显式 rm -rf 指定子目录才清数据 |
| 16G 机器 BE 被 OOM 杀掉 | 组件全开 | 分时启动，优先保 BE |
| curl localhost:9030 返回 000 | MySQL 协议口，不是 HTTP | 用 mysql 协议验证 |
| 验收命令触发镜像拉取 | 用了临时镜像 | 优先宿主客户端与已有容器 |

---

## 5. 组件级排障入口

| 组件 | 优先排查 | 详细文档 |
| --- | --- | --- |
| Doris | priority_networks、conf 可写、FE health、BE 注册、口令 | [components/doris.md](components/doris.md) |
| DS | 宿主 PG 连通、JVM 堆、sql.init.mode、固定 IP | [components/dolphinscheduler.md](components/dolphinscheduler.md) |
| MinIO | 9000 与 9001、BE 侧可达、path-style、凭据 | [components/minio.md](components/minio.md) |
| RustFS | 固定 IP、19000 与 19001、控制台登录、挂载目录属主 | [components/rustfs.md](components/rustfs.md) |
| SeaweedFS | 端口映射、S3 身份、登录边界、数据目录 | 1-02-object-storage/seaweedfs/ |
| Garage | region、bucket allow、无 versioning、无 Object Lock | 1-02-object-storage/garage/ |
| Flink | 六个 jar、checkpoint、fenodes 端口、参数命名 | [components/flink.md](components/flink.md) |
| Superset | SECRET_KEY、Talisman、PyMySQL / MySQLdb shim | [components/superset.md](components/superset.md) |
| Kafka | listener / advertised、副本因子、CLI 路径 | [components/kafka.md](components/kafka.md) |
| StarRocks | amd64 模拟、FE 堆、hostname、.2 端口避让、conf 可写 | [components/starrocks.md](components/starrocks.md) |

---

## 6. 修复项摘要

| 优先级 | 项 | 内容 | 约束 |
| --- | --- | --- | --- |
| **P0** | R1 | Doris &lt;FE_PWD&gt; 真值缺失 | 新增 doris/.env 只在本机；文档统一占位符 |
| **P0** | R2 | 宿主 PG 真实口令明文 | 替换为 &lt;DS_DB_PWD&gt，轮换口令，force-recreate 不加 -v |
| **P0** | R3 | DS 默认管理员口令明文且已推送 | 改占位符并轮换口令 |
| **P1** | R4 | Paimon 版本证据缺口 | 优先换 Flink 侧 jar 到 1.3.1，不动 Doris |
| **P1** | R5 | admin@% 免密 | 与 R1 一并收口，三视角重测 |
| **P2** | R6 | 基线命令被镜像忽略 | 用 stdin 喂 SQL |
| **P2** | R7 | DS 3.4.3 表名变化 | 用 t_ds_workflow_definition |
| **P2** | R8 | 状态与旧口径残留 | 清理教程中的业务动作与旧表述 |
| **P3** | R9 | pyarrow 缺失 | 当前 CSV 链路不需要，保持不装 |

**修复顺序**：R2 + R3 → R1 + R5 → R4 → R6 + R7 + R8 → R9（可跳过）。

**红线**：不改 whd-net / 别名 / 端口 / 编排；不重跑 DS 初始化 SQL；不用 rm -v / down -v；不用 rm -f 重来 Flink / Superset；不为凑全绿把证据缺口判 PASS；修复阶段不建业务资源。

**放行**：全部修复后从闸门 1 全量重测八道闸门，不是只补测 FAIL 项。

---

## 7. FAQ

**Q1：为什么 Doris 必须固定子网和静态 IP？**
A：镜像的 init_fe.sh / entry_point.sh 用正则校验 FE_SERVERS / BE_ADDR，第二段只接受点分十进制 IP；entry_point.sh 还会从 BE_ADDR 推导 PRIORITY_NETWORKS = 前三段 + .0/24。子网、ipv4_address、两份 conf 必须四处同口径。

**Q2：为什么 DS 也要固定 .2？**
A：DS 曾靠自动分配拿到 172.30.0.8（Doris FE 停机后释放），导致 FE 起不来。固定 .2 后三者 IP 互不依赖启动顺序。

**Q3：为什么 curl localhost:9000 通，S3 Load 仍失败？**
A：S3 Load 的下载由 BE 执行，FE 只解析调度。必须在 BE 容器内验证 minio:9000 的 DNS 与端口。

**Q4：为什么 FE 容器内 SELECT 1 成功，DS / Superset 还是连不上？**
A：FE 容器内 127.0.0.1 是特殊免密管理通道；同网络容器和宿主机连接必须带 &lt;FE_PWD&gt。

**Q5：Flink 作业显示 FINISHED，是失败吗？**
A：不是。Doris connector 是有界源，作业数秒后自然结束。判据是 checkpoints.completed >= 1 且 MinIO 出现 snapshot。

**Q6：为什么 Paimon 不需要起容器？**
A：Paimon 是表格式 + connector jar，元数据落在 warehouse 目录（filesystem metastore），由 Flink 读写、Doris 只读回查。

**Q7：为什么 Superset 能连上但建数据集报 No module named 'MySQLdb'？**
A：Superset 的 MySQL 引擎在类型探测时硬 import MySQLdb，与 pymysql 无关。本机 slim 镜像装不上 mysqlclient，需在挂载卷放一个极简 MySQLdb.py shim（E-07）。

**Q8：docker rm -f 后哪些东西会丢？**
A：容器可写层。Superset 的 pip install（部分落在挂载卷则保留）、未提交的作业状态会丢；数据卷不丢。Flink 的 jar 与 SQL 走宿主机挂载，重建不丢。

**Q9：Kafka 为什么没有启动？**
A：Kafka 只交付了文档与编排，属于可选组件，arm64 镜像尚未拉取。StarRocks 与 Milvus 已实测。

**Q10：能不能把项目 SQL 挂进 Flink 容器？**
A：不采用。实际部署未挂 /opt/sql，且镜像忽略 -e；项目 SQL 通过 scripts/run-with-env.sh 展开变量后，通过 stdin 喂给 sql-client.sh embedded，凭据不落盘。

**Q11：为什么 MinIO 的 9001 不能写进 endpoint？**
A：9001 是 Console。S3 API 只走 9000。容器内写 http://minio:9000。

**Q12：Doris Paimon 的 path-style 属性怎么写？**
A：写 s3.path-style-access。Doris S3 Load 写 use_path_style。Flink Paimon 写 s3.path.style.access。

**Q13：Garage 客户端为什么报区域错误？**
A：Garage 的 region 固定 garage。aws 与 boto3 需显式指定。mc 会自动重试。

**Q14：SeaweedFS 哪些界面需要登录？**
A：只有 Admin UI 需要登录。master UI 与 filer UI 无登录。S3 网关走 AK/SK。

**Q15：表格式接入是否已经验证？**
A：本次未执行手动验证命令。Doris、Flink、Paimon 与 Iceberg 状态记为未验证。
