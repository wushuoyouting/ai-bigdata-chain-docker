# Doris

## 1. 定位

湖仓的 OLAP 底座：承担 ODS/DWD/ADS 分层建模、明细与聚合查询、S3 Load 导入，以及通过 Paimon Catalog 只读回查湖表。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | doris/ |
| 部署 | Docker Compose，name: doris |
| 编排 | doris/docker-compose.whd.yml |
| 镜像 | apache/doris:fe-latest / be-latest |
| 实测版本 | doris-4.1.1-rc01-b10073ad9ca（MySQL 协议报 5.7.99） |
| 拓扑 | 单 FE（FOLLOWER）+ 单 BE |
| 网络 | whd-net，FE 172.30.0.8、BE 172.30.0.9 |
| 别名 | doris-fe、fe1；doris-be |

## 3. 端口

| 服务 | 容器端口 | 宿主 | 用途 |
| --- | --- | --- | --- |
| FE | 8030 | 8030 | HTTP / Web UI / Flink fenodes |
| FE | 9030 | 9030 | MySQL 协议 |
| FE | 9010 | 9010 | edit log |
| BE | 8040 | 8040 | BE Web |
| BE | 9050 | 9050 | heartbeat / BE 注册 |

## 4. 关键配置

| 文件 | 关键项 |
| --- | --- |
| docker-compose.whd.yml | FE_SERVERS=fe1:172.30.0.8:9010、FE_ID=1、BE_ADDR=172.30.0.9:9050、depends_on.service_healthy、FE healthcheck 探 9030 |
| conf/fe.conf | priority_networks=172.30.0.0/24、http_port=8030、query_port=9030、-Xmx8192m |
| conf/be.conf | heartbeat_service_address=172.30.0.8、priority_networks=172.30.0.0/24、-Xmx2048m |
| conf/entry_point.sh | BE 入口：校验环境、推导网段、后台启动、健康检查只告警（见 [04](../04-关键脚本与函数说明.md)） |

挂载权限：conf/fe.conf、conf/be.conf **可写**（E-05）；entry_point.sh 只读。

## 5. 启动与初始化

```bash
docker compose -f /Users/wenhuadong/docker/olap/doris/docker-compose.whd.yml up -d
```

等待 FE healthy（首次 1–2 分钟）→ BE 自动注册：

```bash
docker exec doris-fe /usr/bin/mysql -uroot -P9030 -h127.0.0.1 -e 'SHOW BACKENDS\G'
# 期望：Host=172.30.0.9，Alive=true
```

仅在 BE 未自动注册时手工兜底：

```sql
ALTER SYSTEM ADD BACKEND "172.30.0.9:9050";
```

业务库 game_db 已建；安装阶段不建业务表。

## 6. 账号与鉴权

| 账号 | 权限 | 口令 |
| --- | --- | --- |
| root@% | Node_priv, Admin_priv | 非空，真值见本机 doris/.env 的 FE_PWD |
| admin@% | Admin_priv（无 Node_priv） | 历史记录曾免密，准则口径已收口 |

| 来源 | 是否免密 |
| --- | --- |
| FE 容器内 127.0.0.1 | 是（特殊信任路径） |
| 同网络容器 doris-fe:9030 | 否 |
| 宿主机 localhost:9030 | 否 |

> 改口令后必须回填：DS 数据源、Superset URI、sql/ 连接串、项目侧回填表，并从三个视角复测。

## 7. 验证

```bash
# 容器状态
docker compose -f /Users/wenhuadong/docker/olap/doris/docker-compose.whd.yml ps

# 本机协议
MYSQL_PWD="$FE_PWD" mysql -h127.0.0.1 -P9030 -uroot \
  -e 'SELECT version(); SHOW BACKENDS\G'

# 同网络 DNS + TCP
docker run --rm --network whd-net busybox:1.36 \
  sh -c 'getent hosts doris-fe && nc -zv doris-fe 9030'

# BE → FE
docker exec doris-be /usr/bin/mysql -uroot -P9030 -hdoris-fe \
  -p"$FE_PWD" -e 'select current_user()'
```

判据：FE healthy、BE Alive=true、Host=172.30.0.9、三个视角均无 Access denied。

## 8. 与其他组件的关系

| 方向 | 用途 |
| --- | --- |
| MinIO → Doris | 无直接调用；Doris 主动读取 |
| Doris BE → MinIO | S3 Load 下载对象 |
| Doris FE → MinIO | 读 Paimon Catalog 元数据 |
| Flink → Doris FE 8030 | 读 ADS 表 |
| Superset / DS → Doris FE 9030 | 查询 / 调度 SQL |

## 9. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| FE 退出 255，priority_networks does not include the current IP address | 网段与 whd-net 不一致 | 五处网段统一 |
| FE 反复重启，Read-only file system | conf 用了 :ro | 改可写挂载（E-05） |
| Invalid FE_SERVERS format | 第二段写了容器名 | 用点分十进制 IP |
| network whd-net not found | 没先建网络 | 先建 whd-net |
| SHOW BACKENDS 为空 / Alive=false | BE 自动注册失败 | 手工 ALTER SYSTEM ADD BACKEND |
| BE 日志 Health check timed out ... continuing | 修复版脚本只告警 | 不是故障，以 Alive 为准 |
| 本机 Access denied ... (using password: NO) | root@% 非空口令 | 带 -p |
| 容器内 SELECT 1 成功但外部连不上 | loopback 免密被误认为全局免密 | 三视角验证 |
| fenodes 连不上 | 写成 9030 | 用 8030 |
| S3 Load endpoint 不可达 | 只在宿主机测过 | 从 BE 容器验证 |
| conf 末尾多出 priority_networks | 镜像 init 脚本追加 | 正常，不要反复删 |
| 改 name: 后 compose ps 看不到 | 运行中容器 label 仍旧值 | 旧 name 下 down → 改文件 → up -d |
