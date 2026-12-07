# Hive 安装教程

> **本文解决什么**：在 macOS Docker Desktop 上从零装起 Hive 3.1.3 两容器并完成验收。
>
> **适用谁**：macOS arm64 + Docker Desktop 环境，已装好本仓 Hadoop 的学习者。
>
> **读完能做什么**：Metastore 与 HiveServer2 双容器运行，beeline 冒烟通过。

---

## 一、适用范围

| 项 | 取值 |
| --- | --- |
| 版本 | Hive 3.1.3（镜像内置 Hadoop 3.1.0、Tez 0.10.4） |
| 形态 | 两容器：hive-metastore、hive-hiveserver2 |
| 操作系统 | macOS arm64 + Docker Desktop |
| 前置组件 | Hadoop 已按本仓教程装好并验收 |
| 网络 | whd-net 已存在，固定 IP 172.30.0.26 与 172.30.0.27 |

## 二、安装前复核

逐条执行，确认无占用。

```bash
lsof -nP -iTCP:10000 -iTCP:10002 -sTCP:LISTEN
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} | {{.IPv4Address}}{{println}}{{end}}'
docker exec hadoop hdfs dfsadmin -report | grep 'Live datanodes'
psql -h 127.0.0.1 -U root -d postgres -tAc "SELECT 1"
docker images apache/hive:3.1.3
```

预期输出：10000 与 10002 无监听；IP 表无 .26 与 .27；Live datanodes (1)；psql 返回 1；镜像在本地。

避让关系说明：9083 是 Metastore thrift 口，不映射宿主，whd-net 内按别名互访，无宿主冲突。

## 三、安装步骤

### 3.1 宿主 PG 建元数据库

```bash
psql -h 127.0.0.1 -U wenhuadong -d postgres \
  -c 'CREATE DATABASE hive_metastore OWNER root;'
psql -h 127.0.0.1 -U root -d hive_metastore -tAc 'SELECT current_database()'
```

预期输出：CREATE DATABASE 与 hive_metastore。

说明：超级用户角色以本机实际为准（用 SELECT rolname FROM pg_roles WHERE rolsuper 查询）。root 是 DolphinScheduler 元数据库的既有账号，宿主 PG 为 trust 鉴权，口令不校验。

### 3.2 写配置文件

配置放 $(pwd)/5-01-olap/hive/conf/。共两份自建，另需 hadoop 的四份配置（在 $(pwd)/1-01-hadoop/hdfs/conf/ 下，直接复用）。

core-site.xml：

```bash
cat > $(pwd)/5-01-olap/hive/conf/core-site.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
  <property>
    <name>fs.defaultFS</name>
    <value>hdfs://hadoop:9000</value>
  </property>
</configuration>
EOF
```

hive-site.xml：

```bash
cat > $(pwd)/5-01-olap/hive/conf/hive-site.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
  <property>
    <name>hive.metastore.uris</name>
    <value>thrift://hive-metastore:9083</value>
  </property>
  <property>
    <name>hive.metastore.warehouse.dir</name>
    <value>/warehouse</value>
  </property>
  <property>
    <name>hive.server2.thrift.port</name>
    <value>10000</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionURL</name>
    <value>jdbc:postgresql://host.docker.internal:5432/hive_metastore</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionDriverName</name>
    <value>org.postgresql.Driver</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionUserName</name>
    <value>root</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionPassword</name>
    <value>&lt;HIVE_DB_PWD&gt;</value>
  </property>
  <property>
    <name>metastore.metastore.event.db.notification.api.auth</name>
    <value>false</value>
  </property>
  <property>
    <name>hive.server2.enable.doAs</name>
    <value>false</value>
  </property>
</configuration>
EOF
```

预期输出：两份文件就位。口令占位符与宿主 trust 鉴权并存，连接不校验口令，占位符保留原样。

### 3.3 启动 Metastore（首次，自动初始化 schema）

```bash
docker run -d \
  --name hive-metastore \
  --hostname hive-metastore \
  --network whd-net \
  --network-alias hive-metastore \
  --ip 172.30.0.26 \
  --platform linux/amd64 \
  -u 0:0 \
  -e SERVICE_NAME=metastore \
  -e DB_DRIVER=postgres \
  -v $(pwd)/5-01-olap/hive/conf/core-site.xml:/opt/hadoop/etc/hadoop/core-site.xml:ro \
  -v $(pwd)/5-01-olap/hive/conf/hive-site.xml:/opt/hive/conf/hive-site.xml:ro \
  apache/hive:3.1.3
```

预期输出：返回容器 ID。日志先出现 schemaTool completed，再出现 service metastore。首次启动不带 IS_RESUME，entrypoint 自动对 PG 初始化 258 张 schema 表，约一分钟。

### 3.4 启动 HiveServer2（重建一律带 IS_RESUME）

```bash
docker run -d \
  --name hive-hiveserver2 \
  --hostname hive-hiveserver2 \
  --network whd-net \
  --network-alias hive-hiveserver2 \
  --ip 172.30.0.27 \
  --platform linux/amd64 \
  -u 0:0 \
  -p 10000:10000 -p 10002:10002 \
  -e SERVICE_NAME=hiveserver2 \
  -e DB_DRIVER=postgres \
  -e IS_RESUME=true \
  --entrypoint bash \
  -v $(pwd)/5-01-olap/hive/conf/hive-site.xml:/opt/hive/conf/hive-site.xml:ro \
  -v $(pwd)/1-01-hadoop/hdfs/conf/core-site.xml:/opt/hadoop/etc/hadoop/core-site.xml:ro \
  -v $(pwd)/1-01-hadoop/hdfs/conf/hdfs-site.xml:/opt/hadoop/etc/hadoop/hdfs-site.xml:ro \
  -v $(pwd)/1-01-hadoop/hdfs/conf/mapred-site.xml:/opt/hadoop/etc/hadoop/mapred-site.xml:ro \
  -v $(pwd)/1-01-hadoop/hdfs/conf/yarn-site.xml:/opt/hadoop/etc/hadoop/yarn-site.xml:ro \
  apache/hive:3.1.3 \
  -c 'rm -f /opt/tez/lib/hadoop-mapreduce-client-common-2.7.0.jar \
           /opt/tez/lib/hadoop-mapreduce-client-core-2.7.0.jar
      exec /entrypoint.sh'
```

预期输出：返回容器 ID。HiveServer2 Web UI 就绪约需数分钟。

参数说明：

| 参数 | 作用 |
| --- | --- |
| IS_RESUME=true | 跳过 schema 初始化，容器重建必备 |
| --entrypoint bash 与 rm -f | 删除 Tez 自带的 2.7.0 mapreduce-client jar，避免遮蔽 3.1.0 导致本地执行报类缺失 |
| 挂载 hadoop 四份配置 | 作业提交配置与 hadoop 容器同源 |
| -u 0:0 | 容器写宿主挂载与 HDFS 统一 root 身份 |

## 四、启动与验证

```bash
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:10002/
# 期望：200，等待数分钟属正常

docker exec hive-hiveserver2 bash -c \
  'echo > /dev/tcp/hive-metastore/9083 && echo OK'
# 期望：OK

docker exec hive-hiveserver2 beeline \
  -u 'jdbc:hive2://localhost:10000' \
  -e 'create database if not exists whd_test; show databases;'
# 期望：出现 whd_test 与 default
```

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| HS2 就绪 | curl 10002 | 200 |
| Metastore 可达 | HS2 容器内 /dev/tcp 探测 9083 | OK |
| PG 元数据落位 | psql 查 information_schema.tables | 258 张表 |
| DDL 可用 | beeline 建库建表 | 无报错 |
| 数据可查 | beeline insert 后 select | 返回插入的行 |
| HDFS 落盘 | hadoop 容器 hdfs dfs -ls /warehouse/whd_test.db/student | 出现 000000_0 文件 |
| 持久化 | docker restart 全部三容器后再查 | 数据与表定义保留 |
| 固定 IP | docker network inspect whd-net | .26 与 .27 无漂移 |

## 六、故障速查

| 现象 | 根因 | 处理 |
| --- | --- | --- |
| 重建后容器立刻 Exited(1)，日志显示 Schema initialization failed | 未带 IS_RESUME=true，entrypoint 重复初始化 | 重建时加 IS_RESUME=true |
| HS2 反复重试 Error starting HiveServer2，metastore 日志报 Not authorized ... get_current_notificationEventId | notification API 鉴权拒绝 | hive-site.xml 加 metastore.metastore.event.db.notification.api.auth=false 并重启两容器 |
| insert 报 NoClassDefFoundError: org/apache/hadoop/metrics/Updater | Tez lib 的 2.7.0 mapreduce-client jar 遮蔽 3.1.0 | 按启动命令 rm 两个 jar 再进镜像入口 |
| insert 报 User: root is not allowed to impersonate hive | doAs 开启且未配 proxyuser | hive.server2.enable.doAs=false |
| beeline 连接失败 Connection refused | HS2 未就绪 | 等 Web UI 200 后再试 |
| schematool 报 Failed to get schema version（Derby） | Derby 在 macOS bind mount 上无法建库 | 改用宿主 PG，按第三章执行 |
| Version information not found in metastore | 元数据库 schema 缺失或 DB 未建 | 确认 hive_metastore 库存在，重建容器执行初始化 |
| arm64 exec format error | 漏 --platform | 启动命令必须带 --platform linux/amd64 |
