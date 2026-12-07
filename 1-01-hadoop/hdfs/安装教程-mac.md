# Hadoop 安装教程

> **本文解决什么**：在 macOS Docker Desktop 上从零装起 Hadoop 3.3.6 单容器伪集群并完成验收。
>
> **适用谁**：macOS arm64 + Docker Desktop 环境，内存 16G 的学习者。
>
> **读完能做什么**：一条命令起 HDFS 与 YARN，逐条验收通过。

---

## 一、适用范围

| 项 | 取值 |
| --- | --- |
| 版本 | Hadoop 3.3.6 |
| 形态 | 单容器伪集群 |
| 操作系统 | macOS arm64 + Docker Desktop |
| 内存下限 | 16G，四个 JVM 各限堆 512m |
| 网络 | whd-net 已存在，固定 IP 172.30.0.25 |

## 二、安装前复核

逐条执行，确认无占用。

```bash
lsof -nP -iTCP:9870 -iTCP:19002 -iTCP:18088 -sTCP:LISTEN
docker network inspect whd-net --format '{{range .Containers}}{{.Name}} | {{.IPv4Address}}{{println}}{{end}}'
docker images apache/hadoop:3.3.6
```

预期输出：三条命令均无冲突输出。9870、18088 无监听；19002 未被其他容器映射；IP 列表无 172.30.0.25；镜像已在本地。

避让关系说明：宿主 9000 已给 MinIO S3 API，NameNode RPC 改映射 19002。宿主 8088 已给 Superset，YARN UI 改映射 18088。

## 三、安装步骤

### 3.1 建目录

```bash
mkdir -p $(pwd)/1-01-hadoop/hdfs/data/namenode \
         $(pwd)/1-01-hadoop/hdfs/data/datanode
```

预期输出：目录创建成功，无报错。

### 3.2 写配置文件

配置共六份，全部放在 $(pwd)/1-01-hadoop/hdfs/conf/，启动时只读挂载。

core-site.xml：

```bash
cat > $(pwd)/1-01-hadoop/hdfs/conf/core-site.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
  <property>
    <name>fs.defaultFS</name>
    <value>hdfs://hadoop:9000</value>
  </property>
  <property>
    <name>hadoop.tmp.dir</name>
    <value>/tmp/hadoop</value>
  </property>
</configuration>
EOF
```

hdfs-site.xml：

```bash
cat > $(pwd)/1-01-hadoop/hdfs/conf/hdfs-site.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
  <property>
    <name>dfs.namenode.name.dir</name>
    <value>/hadoop/dfs/namenode</value>
  </property>
  <property>
    <name>dfs.datanode.data.dir</name>
    <value>/hadoop/dfs/datanode</value>
  </property>
  <property>
    <name>dfs.replication</name>
    <value>1</value>
  </property>
  <property>
    <name>dfs.permissions.enabled</name>
    <value>false</value>
  </property>
  <property>
    <name>dfs.namenode.safemode.threshold-pct</name>
    <value>0</value>
  </property>
</configuration>
EOF
```

yarn-site.xml：

```bash
cat > $(pwd)/1-01-hadoop/hdfs/conf/yarn-site.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
  <property>
    <name>yarn.resourcemanager.hostname</name>
    <value>hadoop</value>
  </property>
  <property>
    <name>yarn.nodemanager.aux-services</name>
    <value>mapreduce_shuffle</value>
  </property>
  <property>
    <name>yarn.nodemanager.resource.memory-mb</name>
    <value>2048</value>
  </property>
  <property>
    <name>yarn.nodemanager.resource.cpu-vcores</name>
    <value>2</value>
  </property>
  <property>
    <name>yarn.scheduler.minimum-allocation-mb</name>
    <value>256</value>
  </property>
</configuration>
EOF
```

mapred-site.xml：

```bash
cat > $(pwd)/1-01-hadoop/hdfs/conf/mapred-site.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="configuration.xsl"?>
<configuration>
  <property>
    <name>mapreduce.framework.name</name>
    <value>yarn</value>
  </property>
  <property>
    <name>yarn.app.mapreduce.am.env</name>
    <value>HADOOP_MAPRED_HOME=/opt/hadoop</value>
  </property>
  <property>
    <name>mapreduce.map.env</name>
    <value>HADOOP_MAPRED_HOME=/opt/hadoop</value>
  </property>
  <property>
    <name>mapreduce.reduce.env</name>
    <value>HADOOP_MAPRED_HOME=/opt/hadoop</value>
  </property>
  <property>
    <name>mapreduce.application.classpath</name>
    <value>/opt/hadoop/share/hadoop/common/*,/opt/hadoop/share/hadoop/common/lib/*,/opt/hadoop/share/hadoop/hdfs/*,/opt/hadoop/share/hadoop/hdfs/lib/*,/opt/hadoop/share/hadoop/mapreduce/*,/opt/hadoop/share/hadoop/mapreduce/lib/*,/opt/hadoop/share/hadoop/yarn/*,/opt/hadoop/share/hadoop/yarn/lib/*</value>
  </property>
</configuration>
EOF
```

capacity-scheduler.xml：

```bash
cat > $(pwd)/1-01-hadoop/hdfs/conf/capacity-scheduler.xml <<'EOF'
<?xml version="1.0"?>
<configuration>
  <property>
    <name>yarn.scheduler.capacity.root.queues</name>
    <value>default</value>
  </property>
  <property>
    <name>yarn.scheduler.capacity.root.default.capacity</name>
    <value>100</value>
  </property>
  <property>
    <name>yarn.scheduler.capacity.root.default.maximum-capacity</name>
    <value>100</value>
  </property>
  <property>
    <name>yarn.scheduler.capacity.root.default.state</name>
    <value>RUNNING</value>
  </property>
  <property>
    <name>yarn.scheduler.capacity.root.default.user-limit-factor</name>
    <value>1</value>
  </property>
</configuration>
EOF
```

hadoop-env.sh 与 log4j.properties：

```bash
cat > $(pwd)/1-01-hadoop/hdfs/conf/hadoop-env.sh <<'EOF'
export HDFS_NAMENODE_OPTS="-Xmx512m"
export HDFS_DATANODE_OPTS="-Xmx512m"
export YARN_RESOURCEMANAGER_OPTS="-Xmx512m"
export YARN_NODEMANAGER_OPTS="-Xmx512m"
export HADOOP_CLIENT_OPTS="-Xmx512m"
EOF
cat > $(pwd)/1-01-hadoop/hdfs/conf/log4j.properties <<'EOF'
hadoop.root.logger=INFO,console
hadoop.log.dir=.
hadoop.log.file=hadoop.log
log4j.rootLogger=${hadoop.root.logger}
log4j.appender.console=org.apache.log4j.ConsoleAppender
log4j.appender.console.target=System.err
log4j.appender.console.layout=org.apache.log4j.PatternLayout
log4j.appender.console.layout.ConversionPattern=%d{yy/MM/dd HH:mm:ss} %p %c{2}: %m%n
EOF
```

预期输出：七个文件就位。挂载替换了镜像自带的 conf 目录，log4j.properties 必须补，否则启动日志报 WARNING: log4j.properties is not found。

### 3.3 启动容器

```bash
docker run -d \
  --name hadoop \
  --hostname hadoop \
  --network whd-net \
  --network-alias hadoop \
  --ip 172.30.0.25 \
  --platform linux/amd64 \
  -u 0:0 \
  -p 9870:9870 -p 19002:9000 -p 18088:8088 \
  --entrypoint bash \
  -e HDFS_NAMENODE_USER=root -e HDFS_DATANODE_USER=root \
  -e YARN_RESOURCEMANAGER_USER=root -e YARN_NODEMANAGER_USER=root \
  -v $(pwd)/1-01-hadoop/hdfs/conf:/opt/hadoop/etc/hadoop:ro \
  -v $(pwd)/1-01-hadoop/hdfs/data/namenode:/hadoop/dfs/namenode \
  -v $(pwd)/1-01-hadoop/hdfs/data/datanode:/hadoop/dfs/datanode \
  apache/hadoop:3.3.6 \
  -c '[ -f /hadoop/dfs/namenode/VERSION ] || hdfs namenode -format -nonInteractive
      hdfs namenode & hdfs datanode &
      yarn resourcemanager & yarn nodemanager &
      tail -f /dev/null'
```

预期输出：返回一串容器 ID，docker ps 显示 Up。

参数说明：

| 参数 | 作用 |
| --- | --- |
| --hostname hadoop | DataNode 上报与 fs.defaultFS 都用这个名字 |
| --ip 172.30.0.25 | 固定 IP，重建不漂移 |
| -u 0:0 | root 运行，配合 *_USER=root 环境变量绕过 root 检查 |
| --platform linux/amd64 | 官方镜像无 arm64 构建 |
| VERSION 文件判断 | 首次启动自动 format，重建容器不重复格式化 |

## 四、启动与验证

模拟层下四个 JVM 就绪约需一分钟。逐条执行：

```bash
docker exec hadoop hdfs dfsadmin -report | grep 'Live datanodes'
# 期望：Live datanodes (1)
docker exec hadoop hdfs dfs -mkdir -p /warehouse && docker exec hadoop hdfs dfs -ls /
# 期望：列表出现 warehouse
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:9870/dfshealth.html
# 期望：200
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:18088/cluster
# 期望：200
docker exec hadoop yarn node -list | tail -2
# 期望：Total Nodes:1，Node-State RUNNING
```

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| HDFS 可写 | hdfs dfs -mkdir 与 -ls | /warehouse 创建成功 |
| DataNode 存活 | dfsadmin -report | Live datanodes (1) |
| NameNode UI | curl 9870 | 200 |
| YARN UI | curl 18088 | 200 |
| NodeManager 注册 | yarn node -list | Total Nodes:1 且 RUNNING |
| 固定 IP | docker network inspect whd-net | hadoop 为 172.30.0.25 |
| 持久化 | docker restart hadoop 后再查 | 数据与 UI 状态全部保留 |

## 六、故障速查

| 现象 | 根因 | 处理 |
| --- | --- | --- |
| ERROR: namenode can only be executed by root | 未带 -u 0:0 或漏了 *_USER=root | 两者必须同时具备 |
| RM 启动报 Queue configuration missing child queue names for root | 缺 capacity-scheduler.xml | 按第三章补队列文件 |
| AM 报 Could not find or load main class MRAppMaster | mapreduce.application.classpath 只给了 mapreduce 组 | classpath 覆盖 common、hdfs、mapreduce、yarn 四组 |
| 子任务报 org/apache/hadoop/metrics/Updater 类缺失 | 同上，子进程 classpath 不完整 | 同上 |
| 重启后作业失败提示 Name node is in safe mode | 阈值配置未生效 | 配置 safemode.threshold-pct=0 或临时 hdfs dfsadmin -safemode leave |
| exec format error | 拉到 arm64 或漏 --platform | 启动命令必须带 --platform linux/amd64 |
| log4j.properties is not found 警告 | conf 挂载替换了镜像自带目录 | 补写 log4j.properties |
