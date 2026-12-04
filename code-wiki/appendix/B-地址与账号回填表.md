# 附录 B · 回填表

> 来源：安装手册（完整收录）。用途：统一 04/05/06 等业务文档中的占位符，避免每篇重写；**真实值只在本机 .env，不写入本 Wiki**。

## 1. 占位符总表

| 占位符 | 含义 | 默认值 / 判据 |
| --- | --- | --- |
| &lt;NETWORK&gt; | 共享网络 | whd-net |
| &lt;FE_QUERY_HOST&gt; | FE 容器别名 | doris-fe |
| &lt;FE_QUERY_PORT&gt; | FE MySQL 协议**容器内部**端口 | 9030 |
| &lt;FE_LOCAL_HOST&gt; | 本机访问 FE | 127.0.0.1 |
| &lt;FE_USER&gt; / &lt;FE_PWD&gt; | Doris 账号 | root / &lt;FE_PWD&gt，**非空口令**；真值仅在本机 doris/.env（FE_PWD 键），admin 已收口 |
| &lt;DS_WEB_URL&gt; | DS UI | http://localhost:12345/dolphinscheduler/ui |
| &lt;DS_ADMIN&gt; / &lt;DS_PWD&gt; | DS 登录账号 | 默认 admin，口令见本机 |
| &lt;DS_DB_USER&gt; / &lt;DS_DB_PWD&gt; | DS 元数据库账号 | 主线 root / &lt;DS_DB_PWD&gt，备选 owen |
| &lt;MINIO_ENDPOINT_IN&gt; | 容器内 S3 endpoint | http://minio:9000 |
| &lt;MINIO_ENDPOINT_LOCAL&gt; | 本机 S3 endpoint | http://localhost:9000 |
| &lt;MINIO_CONSOLE&gt; | MinIO Console | http://localhost:9001 |
| &lt;MINIO_TAG&gt; / &lt;MC_TAG&gt; | MinIO / mc 镜像 tag | 固定 RELEASE.YYYY-MM-DDTHH-MM-SSZ 形式，**不用 latest**；实际值见本机 minio/.env，装完登记 组件手册 |
| &lt;MINIO_AK&gt; / &lt;MINIO_SK&gt; | MinIO 根凭据 | 随机生成、≥8 位、不用默认值；真值见本机 minio/.env |
| &lt;FLINK_TAG&gt; | Flink 镜像 tag | 固定明确版本，与三个 connector jar 的 Flink 版本一致；见本机 flink/.env |
| &lt;FLINK_JM_URL_LOCAL&gt; / &lt;FLINK_JM_URL_IN&gt; | Flink UI | http://localhost:8081 / http://flink-jobmanager:8081 |
| &lt;SUPERSET_URL&gt; | Superset UI | http://localhost:8088 |
| &lt;SUPERSET_TAG&gt; | Superset 镜像 tag | 固定明确版本，**不用 latest**；见本机 superset/.env |
| &lt;SUPERSET_SECRET_KEY&gt; | Superset 会话签名密钥 | openssl rand -base64 42 生成一次并长期复用；真值见本机 superset/.env |
| &lt;SUPERSET_ADMIN&gt; / &lt;SUPERSET_ADMIN_PWD&gt; | Superset 管理员 | admin / 启动前随机生成，首次登录即非默认口令 |

## 2. 本机凭据文件

| 文件 | 关键键 | 权限 |
| --- | --- | --- |
| doris/.env | FE_USER、FE_PWD、FE_ADMIN_USER、FE_ADMIN_PWD | 600 |
| minio/.env | MINIO_TAG、MC_TAG、MINIO_AK、MINIO_SK | 600 |
| flink/.env | FLINK_TAG | 600 |
| superset/.env | SUPERSET_TAG、SUPERSET_SECRET_KEY、SUPERSET_ADMIN_PWD | 600 |
| dolphinscheduler/.env | DS_USER、DS_PASSWORD | 600 |
| dolphinscheduler/conf/dolphinscheduler.env | SPRING_DATASOURCE_*、JAVA_OPTS、SPRING_SQL_INIT_MODE | 600 |
| starrocks/.env | SR_ROOT_PWD（**未创建**：root 当前空口令未改密；改密后创建并回填） | 600 |

加载方式：

```bash
set -a
. /Users/wenhuadong/docker/<组件>/.env
set +a
```

真实口令 / 密钥**不写进任何文档、不贴进日志、不进仓库**；本 Wiki 只出现占位符。

## 3. 两套鉴权别混

| 项 | 规则 |
| --- | --- |
| 宿主 PostgreSQL | pg_hba.conf 为 trust，&lt;DS_DB_PWD&gt; 在 PG 侧不校验 |
| Doris root@% | **真校验口令**；只有 FE 容器内 127.0.0.1 免密 |
| DS / Superset 连 FE | 必须带 &lt;FE_PWD&gt; |

## 4. Doris 账号现状

| 账号 | 权限 | 口令 |
| --- | --- | --- |
| root@% | Node_priv, Admin_priv | 非空，真值见 doris/.env |
| admin@% | Admin_priv | 历史记录曾免密；准则口径已收口，以实测为准 |

改口令后必须同步回填：DS 数据源、Superset 数据源 URI、项目 sql/ 连接串，并按三视角（本机 / 同网络容器 / 容器→宿主）重测。

## 5. 地址速查

| 场景 | 写法 |
| --- | --- |
| 本机浏览器 / 客户端 → UI | localhost:&lt;宿主映射端口&gt; |
| 同网络容器 → 同网络容器 | http://&lt;别名&gt;:&lt;容器内部端口&gt; |
| 容器 → 宿主机服务 | host.docker.internal:&lt;宿主端口&gt; |
| 任意组件 → MinIO | http://minio:9000 |
| Superset / DS → Doris FE | doris-fe:9030 |
| Flink connector → Doris FE | doris-fe:8030 |
| whd-net 固定 IP 速查 | 固定 IP 分配表：常驻组件 .2 ~ .18 静态，临时容器 .100 ~ .199；详见 06 §2 |
