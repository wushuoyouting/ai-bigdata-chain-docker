# Flink + Paimon

## 1. 定位

计算层：从 Doris 读取 ADS 结果表，写回 MinIO 上的 Paimon 表，使 Doris 能以只读 Catalog 回查对账，形成「湖 → 仓 → 湖」闭环。

> **Paimon 不是独立服务**，不需要起容器；它是表格式 + 一组 connector jar。需要部署的只有 Flink 的 JobManager 与 TaskManager。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | flink/ |
| 部署 | 两条 docker run（JM → TM） |
| 镜像 | flink:1.20.5-java11（flink/.env 的 FLINK_TAG） |
| 网络 | whd-net，别名 flink-jobmanager / flink-taskmanager，固定 IP JM .7 / TM .8 |
| 端口 | JM 8081（UI/REST）；6123 仅容器内 RPC |
| 数据卷 | flink/checkpoints:/checkpoints（JM/TM 共享） |

## 3. 六个 jar

| 容器内名 | 源文件 | 作用 | 放置方式 |
| --- | --- | --- | --- |
| paimon-flink.jar | paimon-flink-1.20-2.0.0.jar（历史文件名，内容为 1.3.1） | Flink 读写 Paimon | 单文件 :ro 挂载 |
| flink-doris-connector.jar | flink-doris-connector-1.20-25.1.0.jar | Flink 读 Doris | 单文件 :ro 挂载 |
| flink-s3-fs-hadoop.jar | flink-s3-fs-hadoop-1.20.5.jar | 识别 s3:// | 单文件 :ro 挂载 |
| paimon-s3.jar | paimon-s3-1.3.1.jar | 注册 Paimon s3 FileIO | docker cp（E-08） |
| hadoop-hdfs-client.jar | hadoop-hdfs-client-3.3.4.jar | 补 HdfsConfiguration | docker cp（E-08） |
| hadoop-mapreduce-client-core.jar | hadoop-mapreduce-client-core-3.3.4.jar | 补 Parquet 统计所需 FileInputFormat | docker cp（E-08） |

版本收敛：Doris FE 内置 Paimon 为 1.3.1，Flink 侧固定 1.3.1。jars/paimon-flink-1.20-2.0.0.jar 是历史命名，实际内容已收敛为 1.3.1；旧 2.0.0 归档在 jars/archive/。

## 4. 关键运行参数

| 参数 | 值 | 原因 |
| --- | --- | --- |
| JOB_MANAGER_RPC_ADDRESS | flink-jobmanager | TM 找 JM |
| state.checkpoints.dir | file:///checkpoints | JM/TM 同一卷 |
| execution.checkpointing.interval | 10s | **Paimon commit 绑定 checkpoint** |
| taskmanager.numberOfTaskSlots | 2 | 与验收 slots-total >= 2 对齐 |
| taskmanager.memory.process.size | 1024m | 16G 机器给 TM 留 1G |
| parallelism.default | 2 | 30 万事件量级足够 |

## 5. 启动顺序

```bash
# 起：JM → TM
docker start flink-jobmanager
docker start flink-taskmanager

# 停：TM → JM
docker stop flink-taskmanager flink-jobmanager
```

补丁 jar 必须在容器创建后 docker cp：

```bash
for c in flink-jobmanager flink-taskmanager; do
  docker cp flink/jars/paimon-s3-1.3.1.jar $c:/opt/flink/lib/paimon-s3.jar
  docker cp flink/jars/hadoop-hdfs-client-3.3.4.jar $c:/opt/flink/lib/hadoop-hdfs-client.jar
  docker cp flink/jars/hadoop-mapreduce-client-core-3.3.4.jar $c:/opt/flink/lib/hadoop-mapreduce-client-core.jar
done
```

## 6. 验证

```bash
# 集群
curl -fsS http://localhost:8081/overview | head -c 300
# 期望：taskmanagers >= 1、slots-total >= 2

# TM 注册
docker logs flink-taskmanager --tail 50 | grep -iE 'register|success|error'

# jar 齐备
for c in flink-jobmanager flink-taskmanager; do
  docker exec $c ls /opt/flink/lib/ | grep -Ei 'paimon|doris|s3|hadoop'
done

# SQL Client 冒烟
printf 'SHOW CATALOGS;\nQUIT;\n' | \
  docker exec -i flink-jobmanager /opt/flink/bin/sql-client.sh embedded
```

## 7. SQL 脚本

| 脚本 | 作用 |
| --- | --- |
| sql/01_paimon_catalog.sql | 开 checkpoint；建 paimon_lake Catalog（filesystem，warehouse s3://lakehouse/paimon）；建 game_db.ADS_USER_PURCHASE_TRENDS |
| sql/02_ads_to_paimon.sql | 建 Doris 源表（fenodes=doris-fe:8030）；建 Paimon Catalog；INSERT INTO ... SELECT 写回 |

> 本机容器**未挂载 /opt/sql**，且镜像忽略 -e；项目 SQL 通过 scripts/run-with-env.sh 展开变量后，用 stdin 喂进 sql-client.sh embedded，凭据不落盘。

## 8. 参数命名

| 含义 | Flink / Paimon | Doris 4.1.x Catalog |
| --- | --- | --- |
| 类型 | 'type'='paimon' | "type"="paimon" |
| metastore | 'metastore'='filesystem' | 默认 filesystem，无需写 |
| warehouse | s3://lakehouse/paimon | 必须完全一致 |
| endpoint | 's3.endpoint'='http://minio:9000' | "s3.endpoint"="http://minio:9000" |
| 凭据 | s3.access-key / s3.secret-key（连字符） | s3.access_key / s3.secret_key（下划线） |
| path-style | 's3.path.style.access'='true' | "s3.path-style-access"="true"（连字符） |

## 9. 与其他组件的关系

| 方向 | 用途 |
| --- | --- |
| Flink → Doris FE 8030 | 读 ADS（fenodes） |
| Flink → MinIO 9000 | 写 Paimon warehouse |
| DS → Flink JM 8081 | T06 校验作业状态 |
| Doris FE → MinIO | 只读回查 Paimon |

## 10. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| ClassNotFoundException: org.apache.paimon... | jar 没放 TM 或只放了 JM | JM/TM 各一份 |
| ClassNotFoundException: HdfsConfiguration | 缺 HDFS 客户端 | 补 hadoop-hdfs-client |
| Unable to load AWS credentials | 缺 paimon-s3 bundle | 补 paimon-s3-1.3.1.jar |
| 作业反复 RESTARTING，只有 data 没有 snapshot | 缺 FileInputFormat | 补 hadoop-mapreduce-client-core |
| -f /opt/sql/xxx.sql 文件不存在 / -e 无效 | 未挂 /opt/sql + 镜像忽略 -e | 用 stdin |
| Doris Catalog Could not find a file io implementation for scheme 's3' | 只写了旧参数名 | 补 fs.minio.support + minio.* + paimon.s3.*；先 DROP CATALOG |
| 作业 FINISHED 被判失败 | 有界源自然结束 | 看 checkpoint 与 snapshot |
| No FileSystem for scheme "s3" | 缺 S3 jar | paimon-s3 / flink-s3-fs-hadoop 两边都放 |
| Could not find a suitable table factory for 'doris' | 缺 connector 或版本不匹配 | 下对应 Flink 版本 jar |
| 单文件挂载后类加载异常 | 宿主 jar 不存在，Docker 建了同名目录 | 起容器前 ls -l jars/ |
| 整目录挂 /opt/flink/lib 后起不来 | 覆盖镜像自带 jar | 用单文件挂载 |
| TM 在 Dashboard 看不到 | RPC 地址 / 别名 / 网络不对 | 显式设 flink-jobmanager |
| 作业 RUNNING 但 MinIO 无文件 | checkpoint 未开 | 设 execution.checkpointing.interval |
| Connection refused: doris-fe:8030 | fenodes 写成 9030 或 FE 未接网络 | 用 8030 |
| 读不到表 | 库名/表名错，或源是物化视图 | SHOW TABLES 核对；必要时落物理表 |
