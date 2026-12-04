# DS

## 1. 定位

任务调度中心：承载项目阶段的数据源、项目、工作流与任务卡，串联「造数 → 入仓 → 建模 → 写回 → 对账」。当前公共层只保证服务可用，不建任何数据源与工作流。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | dolphinscheduler/ |
| 部署 | Docker Compose 单服务，name: dolphinscheduler |
| 编排 | dolphinscheduler/conf/docker-compose.whd.yml |
| 环境变量 | dolphinscheduler/conf/dolphinscheduler.env |
| 镜像 | apache/dolphinscheduler-standalone-server:3.4.3（arm64，约 4.45GB） |
| 元数据库 | **宿主机** Homebrew PostgreSQL 14.20 的 dolphinscheduler 库 |
| 网络 | whd-net，固定 172.30.0.2，别名 ds-standalone |
| 端口 | 12345（UI/API）、25333（API） |

## 3. 关键配置

| 配置 | 值 | 作用 |
| --- | --- | --- |
| SPRING_PROFILES_ACTIVE | postgresql | 启用 PG 驱动与 Quartz PostgreSQLDelegate |
| SPRING_DATASOURCE_URL | jdbc:postgresql://host.docker.internal:5432/dolphinscheduler | 容器连宿主 PG |
| SPRING_DATASOURCE_USERNAME | root | 库与 64 张表 owner |
| SPRING_SQL_INIT_MODE | never | 防止启动时重跑 DROP TABLE 清库 |
| JAVA_OPTS | -Xms512m -Xmx2g -Xmn512m ... | 镜像默认 4G 会 OOM |
| TZ / SPRING_JACKSON_TIME_ZONE | Asia/Shanghai | 时区一致 |
| ipv4_address | 172.30.0.2 | 防止漂移占用 FE 的 .8 |
| healthcheck | curl .../ui/login，start_period: 120s | standalone 启动慢 |

> 编排的相对路径以 conf/ 为基准：env_file: ./dolphinscheduler.env、volumes: ../volumes/ds/...。执行必须用 -f 指定绝对路径，**不要在组件根再放第二份编排**。

## 4. 宿主数据库现状

| 项 | 值 |
| --- | --- |
| PostgreSQL | Homebrew 14.20，数据目录 /opt/homebrew/var/postgresql@14 |
| 库 | dolphinscheduler（已存在，**不创建、不删除**） |
| 表 | 64 张，owner 全部为 root |
| schema 版本 | t_ds_version = 3.4.3 |
| 业务数据 | t_ds_user=1（默认 admin）、t_ds_project=0、t_ds_datasource=0 |
| 监听 / 鉴权 | listen_addresses=localhost；pg_hba.conf 全 trust |

> 容器经 host.docker.internal 进来的连接被转发为 127.0.0.1，正好命中现有 trust 规则，因此**不需要改宿主 PG 配置**。

## 5. 启动与验证

```bash
docker compose -f /Users/wenhuadong/docker/scheduling/dolphinscheduler/conf/docker-compose.whd.yml up -d
docker compose -f /Users/wenhuadong/docker/scheduling/dolphinscheduler/conf/docker-compose.whd.yml ps
```

UI：http://localhost:12345/dolphinscheduler/ui；默认账号 admin，口令见本机 dolphinscheduler/.env。

四视角验证：

```bash
# 1 本机 UI
curl -fsS -o /dev/null -w '%{http_code}\n' \
  http://localhost:12345/dolphinscheduler/ui/login

# 2 容器 → 宿主 PG
docker exec ds-standalone bash -c \
  'echo > /dev/tcp/host.docker.internal/5432 && echo OK'

# 3 容器 → Doris FE
docker exec ds-standalone sh -c 'getent hosts doris-fe'
docker exec ds-standalone bash -c 'echo > /dev/tcp/doris-fe/9030 && echo OK'

# 4 网络成员与项目名
docker network inspect whd-net \
  --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
docker inspect ds-standalone \
  --format '{{index .Config.Labels "com.docker.compose.project"}}'
```

持久化复核：UI 建项目 → compose restart ds-standalone → 项目仍在，宿主 PG 表数仍为 64、t_ds_project 未归零。

## 6. 红线

| 禁止 | 原因 |
| --- | --- |
| CREATE DATABASE / DROP DATABASE dolphinscheduler | 库已存在且有既有会话 |
| 重跑 sql/dolphinscheduler_postgresql.sql | 开头 DROP TABLE IF EXISTS，会清空 64 张表 |
| 改 SPRING_SQL_INIT_MODE | 启动会重跑清库 SQL |
| down -v | 卷数据丢失 |
| 改固定 IP .4 | 会与 FE/BE 的静态 IP 冲突 |
| 在组件根目录再放一份编排 | 相对路径基准变化，两处口径分叉 |

## 7. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| FATAL: role "root" does not exist | 账号准备未做 | 换机器时按 README 5.2 建角色 |
| CREATE ROLE root 已存在 | 重复执行准备 SQL | 只做复核 |
| 启动后表被清空 / admin 密码被重置 | spring.sql.init 重跑了 SQL | 固定 SPRING_SQL_INIT_MODE=never |
| permission denied for table t_ds_* | 非表 owner 且未授权 | 复核表属主与 has_table_privilege |
| FATAL: no pg_hba.conf entry | 非 macOS / 没走 Docker Desktop 转发 | Linux 需 host-gateway |
| JDBC 写 localhost:5432 连不上 | 容器内 localhost 指自己 | 写 host.docker.internal |
| Exited (137) / OOM | 镜像默认 4G | 限堆 2g |
| OverLoad ... cannot consumes commands | 宿主 CPU 采样 100% 触发保护 | UI 200 且能建项目即视为可用 |
| UI 502 / 登录页打不开 | standalone 启动慢 | 等 1–2 分钟看日志 |
| 重启后项目消失 | 用了默认 H2 | 确认 postgresql profile 生效 |
| 建 Doris 数据源 Access denied | Doris root 非空口令 | 填 &lt;FE_PWD&gt; |
| t_ds_process_definition 不存在 | DS 3.4.3 表名变化 | 用 t_ds_workflow_definition |
