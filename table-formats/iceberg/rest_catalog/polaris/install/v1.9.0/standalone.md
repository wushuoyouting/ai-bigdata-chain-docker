> 官方中文教程：暂无。官方文档：https://polaris.apache.org/releases/1.9.0/

> **本文范围**：用 Docker 起一个 Apache Polaris 1.9.0。持久化用宿主 PostgreSQL，对象存储用现有 MinIO。装完验到服务健康、能建 Catalog、能被客户端访问。不覆盖 Kubernetes 部署与云托管方案。

# Polaris 安装

> **一句话结论**：一个 polaris 容器加一个 PG 库。镜像为 apache/polaris:1.9.0。库为 polaris_meta，schema 为 polaris_schema。端口 8181 提供 Catalog API，8182 提供健康检查。验收三条：健康返回 UP、令牌能签发、Catalog 能建。

> **本文解决什么**：本机需要一套 REST Catalog，让多引擎共享同一批 Iceberg 表。本文给出单容器安装法。
>
> **适用谁**：已装 Docker Desktop、已有 PostgreSQL 与 MinIO 的用户。
>
> **读完能做什么**：建库建 schema、bootstrap、启动服务、建 Catalog、验收与排错。

> **核对时点**：2026-11-28。macOS / Docker Desktop。宿主 PostgreSQL 14.20，MinIO 在 whd-net 的 .2，ClickHouse 在 .20。8181 与 8182 安装前空闲。Polaris 用 .4。服务端与管理工具镜像均为 1.9.0，已从 Docker Hub 拉取。实测安装一次成功，ClickHouse 已通过 REST 完成建表写入读回。

---

## 一、适用范围

| 项 | 取值 |
| --- | --- |
| 版本 | Apache Polaris 1.9.0 |
| 形态 | 单容器，relational-jdbc 持久化 |
| 操作系统 | macOS / Docker Desktop |
| 内存下限 | 宿主可用 2G，容器不设硬上限 |
| 网络 | whd-net，固定 IP 172.30.0.4 |
| 端口 | 宿主 8181 与 8182 映射容器同名端口 |
| 持久化 | 宿主 PostgreSQL 14.20，库 polaris_meta，schema polaris_schema |
| 对象存储 | 现有 MinIO，地址 http://minio:9000 |
| 不覆盖 | Kubernetes Helm 部署、云托管 Catalog、MongoDB 后端 |

> Polaris 的 1.9.0 版本按 ASF 发布规范命名。不用 latest 标签，避免升级时配置漂移。

---

## 二、安装前复核

```bash
lsof -nP -iTCP:8181 -iTCP:8182 -sTCP:LISTEN || echo '8181/8182 空闲'

docker ps --filter name=minio \
  --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'

docker network inspect whd-net \
  --format '{{range .Containers}}{{.Name}} | {{.IPv4Address}}{{println}}{{end}}'

docker network inspect whd-net \
  --format '{{range .Containers}}{{.IPv4Address}}{{println}}{{end}}' | grep -E '172\.30\.0\.4'

psql -h 127.0.0.1 -U root -d postgres -c 'select current_user, version();' | head -3
```

| 检查项 | 期望 | 不满足时 |
| --- | --- | --- |
| 8181 与 8182 | 空闲 | 冲突时只改映射左侧宿主端口 |
| MinIO 容器 | 状态 Up，监听 9000 | 按 MinIO 安装教程启动 |
| whd-net | 存在，含 minio | 不存在时按根 README 创建，不要删了重建 |
| 静态 IP | .4 未被占用 | 核对占用容器，换空闲地址并同步全文 |
| PostgreSQL | 能连，用户有建库权限 | 启动 Homebrew PostgreSQL 或换有权限的账号 |

> Polaris 容器在 whd-net 内访问宿主 PG。宿主 PG 只监听 127.0.0.1，URL 必须写 host.docker.internal:5432，不能写 localhost。

---

## 三、安装步骤

### 3.1 加载凭据

所有凭据从 Iceberg 根目录的 .env 读取。首次安装前，先复制 .env.example 为 .env 并填入实际值。

```bash
set -a
. /Users/wenhuadong/docker/table-formats/iceberg/.env
set +a
echo "Polaris 账号已加载=${POLARIS_CLIENT_ID:+yes}  PG 口令已加载=${POLARIS_DB_PWD:+yes}"
```

预期两项均为 yes。后续命令都依赖当前 shell 的这些变量。

> .env 模板见 table-formats/iceberg/.env.example。真实 .env 权限设为 600，已被 gitignore 排除，不进仓库。

### 3.2 建库与 schema

Polaris 不创建 schema，这一步必须由 DBA 完成。库名 polaris_meta，schema 名 polaris_schema。

本机 root 无建库权限，须用超级用户 wenhuadong 建库并指定 owner。

```bash
psql -h 127.0.0.1 -U wenhuadong -d postgres \
  -c "CREATE DATABASE polaris_meta OWNER root;"

PGPASSWORD="$POLARIS_DB_PWD" psql -h 127.0.0.1 -U root -d polaris_meta \
  -c "CREATE SCHEMA polaris_schema AUTHORIZATION root;"
```

预期输出 CREATE DATABASE 与 CREATE SCHEMA。库或 schema 已存在时报错，可忽略。

> PG 用户须对 polaris_schema 有 USAGE 权限。bootstrap 阶段还需要 CREATE 权限。生产环境按最小权限原则单独授权，本机学习直接用 root。

### 3.3 bootstrap

bootstrap 创建 Polaris 的表与 root Principal。每个 realm 只做一次，命令幂等。

凭据从 Iceberg 根目录的 .env 读取。首次安装前，先复制 .env.example 为 .env 并填入实际值。

```bash
set -a
. /Users/wenhuadong/docker/table-formats/iceberg/.env
set +a
echo "AK 已加载=${POLARIS_CLIENT_ID:+yes}  PG 口令已加载=${POLARIS_DB_PWD:+yes}"
```

预期两项均为 yes。POLARIS_CLIENT_SECRET 是本安装为 root Principal 指定的密钥，与 PG 口令分开。

> .env 模板见 table-formats/iceberg/.env.example。真实 .env 权限设为 600，已被 gitignore 排除。

执行 bootstrap。

```bash
docker run --rm \
  --network whd-net \
  -e polaris.persistence.type=relational-jdbc \
  -e quarkus.datasource.username=root \
  -e quarkus.datasource.password="$POLARIS_DB_PWD" \
  -e quarkus.datasource.jdbc.url='jdbc:postgresql://host.docker.internal:5432/polaris_meta' \
  -e quarkus.datasource.jdbc.additional-jdbc-properties.currentSchema=POLARIS_SCHEMA \
  apache/polaris-admin-tool:1.9.0 \
  bootstrap -r POLARIS -c POLARIS,root,"$POLARIS_CLIENT_SECRET"
```

预期输出为空或提示成功，PG 库中出现 polaris_schema 下的表。

> 官方文档的 schema 名默认大写，PG 会折叠为小写，两者等价。若用其它 schema 名，须同时改这里的 currentSchema 与 3.1 的 CREATE SCHEMA。

验证 bootstrap 结果。

```bash
psql -h 127.0.0.1 -U root -d polaris_meta \
  -c "select count(*) from polaris_schema.entities;"
```

预期返回大于 0 的行数。

### 3.4 启动 Polaris 服务

Polaris 访问 MinIO 需要 AWS 区域与凭据。先加载 MinIO 凭据，再启动容器。

```bash
set -a
. /Users/wenhuadong/docker/object-storage/minio/.env
set +a

docker run -d \
  --name polaris \
  --hostname polaris \
  --network whd-net \
  --ip 172.30.0.4 \
  -p 8181:8181 \
  -p 8182:8182 \
  -e POLARIS_PERSISTENCE_TYPE=relational-jdbc \
  -e QUARKUS_DATASOURCE_JDBC_URL='jdbc:postgresql://host.docker.internal:5432/polaris_meta' \
  -e QUARKUS_DATASOURCE_USERNAME=root \
  -e QUARKUS_DATASOURCE_PASSWORD="$POLARIS_DB_PWD" \
  -e POLARIS_REALMS=POLARIS \
  -e POLARIS_REALM_CONTEXT_REQUIRE_HEADER=false \
  -e AWS_REGION=us-east-1 \
  -e AWS_ACCESS_KEY_ID="$MINIO_AK" \
  -e AWS_SECRET_ACCESS_KEY="$MINIO_SK" \
  -e AWS_ENDPOINT_URL_S3='http://minio:9000' \
  apache/polaris:1.9.0
```

预期输出一串容器 ID。docker ps 显示容器 Up。

> 缺 AWS_REGION 时，通过 REST 建表报 Unable to load region。缺 AWS 凭据时报 Unable to load credentials。三个变量缺一不可。

| 参数 | 作用 |
| --- | --- |
| --ip 172.30.0.4 | 固定 IP，Iceberg 基线分配，重建不漂移 |
| -p 8181:8181 | Catalog API，供宿主校验与客户端访问 |
| -p 8182:8182 | 健康检查与指标 |
| POLARIS_PERSISTENCE_TYPE | 持久化后端，relational-jdbc 对应 PostgreSQL |
| QUARKUS_DATASOURCE_* | 连接宿主 PG 的地址与凭据 |
| POLARIS_REALMS | 允许的 realm，本机只开 POLARIS |
| POLARIS_REALM_CONTEXT_REQUIRE_HEADER | 本机设为 false，无 realm 头时用默认 realm |
| AWS_REGION | S3 签名区域，缺失时建表报 region 错误 |
| AWS_ACCESS_KEY_ID | MinIO 访问账号，来自 minio/.env |
| AWS_SECRET_ACCESS_KEY | MinIO 访问密钥，来自 minio/.env |
| AWS_ENDPOINT_URL_S3 | S3 兼容端点，指向 minio:9000 |

> 生产环境须把 require-header 设为 true，并配置 OAuth2 密钥。本机学习为简化连接，暂用默认值。生产检查清单见官方配置的 production 章节。

### 3.5 签发令牌

客户端用 Principal 凭据换 access token。

```bash
curl -sS -X POST http://localhost:8181/api/catalog/v1/oauth/tokens \
  -d "grant_type=client_credentials" \
  -d "client_id=$POLARIS_CLIENT_ID" \
  -d "client_secret=$POLARIS_CLIENT_SECRET" \
  -d "scope=PRINCIPAL_ROLE:ALL"
```

预期返回 json，含 access_token 字段，expires_in 为 3600。

### 3.6 创建 Catalog

实测确认：apache/polaris:1.9.0 与 apache/polaris-admin-tool:1.9.0 都不含 polaris CLI。CLI 是独立客户端工具，不在镜像内。因此用管理 API 创建 Catalog。

先取令牌。

```bash
export POLARIS_TOKEN=$(curl -sS -X POST \
  http://localhost:8181/api/catalog/v1/oauth/tokens \
  --user "root:$POLARIS_CLIENT_SECRET" \
  -d 'grant_type=client_credentials' \
  -d 'scope=PRINCIPAL_ROLE:ALL' \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])')
```

创建 Catalog。注意三个实测细节：路径末尾带斜杠，请求体包一层 catalog，allowedLocations 是字符串数组。

```bash
curl -sS -X POST http://localhost:8181/api/management/v1/catalogs/ \
  -H "Authorization: Bearer $POLARIS_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "catalog": {
      "name": "iceberg_catalog",
      "type": "INTERNAL",
      "properties": {"default-base-location": "s3://lakehouse/iceberg/"},
      "storageConfigInfo": {
        "storageType": "S3",
        "allowedLocations": ["s3://lakehouse/iceberg/"],
        "endpoint": "http://minio:9000",
        "endpointInternal": "http://minio:9000",
        "pathStyleAccess": true,
        "stsUnavailable": true,
        "region": "us-east-1"
      }
    }
  }'
```

预期返回 HTTP 201 与 Catalog json。

| 字段 | 作用 |
| --- | --- |
| allowedLocations | 字符串数组，不是对象数组 |
| endpoint | 客户端看到的 S3 地址 |
| endpointInternal | Polaris 服务端访问的地址 |
| pathStyleAccess | MinIO 必须开启，否则桶被解析成子域名 |
| stsUnavailable | MinIO 无 STS，设为 true 禁用凭证下发 |
| region | S3 签名区域 |

> stsUnavailable=true 会禁用凭证下发。因此客户端必须自带 MinIO 凭据。这是 MinIO 环境的固有限制。生产用支持 STS 的对象存储时，不设此项，客户端无需持有存储密钥。

若 Catalog 已存在且需改配置，删除后重建。删除要求 Catalog 为空，先删 namespace，再删 Catalog。

```bash
curl -sS -o /dev/null -w '%{http_code}\n' -X DELETE \
  "http://localhost:8181/api/catalog/v1/iceberg_catalog/namespaces/demo_db" \
  -H "Authorization: Bearer $POLARIS_TOKEN"
curl -sS -o /dev/null -w '%{http_code}\n' -X DELETE \
  http://localhost:8181/api/management/v1/catalogs/iceberg_catalog \
  -H "Authorization: Bearer $POLARIS_TOKEN"
```

预期两次均为 204。

---

## 四、启动与验证

### 4.1 检查服务状态

```bash
docker ps --filter name=polaris \
  --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
```

预期状态 Up，端口含 8181 与 8182。

### 4.2 健康检查

```bash
curl -fsS http://localhost:8182/q/health/ready
```

预期返回 json，status 为 UP。

### 4.3 确认 Catalog

```bash
export POLARIS_TOKEN=$(curl -s http://localhost:8181/api/catalog/v1/oauth/tokens \
  --user "$POLARIS_CLIENT_ID:$POLARIS_CLIENT_SECRET" \
  -d 'grant_type=client_credentials' \
  -d 'scope=PRINCIPAL_ROLE:ALL' | python3 -c 'import sys,json; print(json.load(sys.stdin)["access_token"])')

curl -s http://localhost:8181/api/management/v1/catalogs \
  -H "Authorization: Bearer $POLARIS_TOKEN"
```

预期返回含 iceberg_catalog 的列表。

### 4.4 建 namespace 与表

通过 REST 建一张测试表，验证元数据能写入 MinIO。

```bash
curl -sS -X POST \
  "http://localhost:8181/api/catalog/v1/iceberg_catalog/namespaces" \
  -H "Authorization: Bearer $POLARIS_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"namespace":["demo_db"]}'

curl -sS -X POST \
  "http://localhost:8181/api/catalog/v1/iceberg_catalog/namespaces/demo_db/tables" \
  -H "Authorization: Bearer $POLARIS_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "events",
    "schema": {
      "type": "struct",
      "schema-id": 0,
      "fields": [
        {"id": 1, "name": "id", "required": true, "type": "long"},
        {"id": 2, "name": "name", "required": false, "type": "string"}
      ]
    },
    "location": "s3://lakehouse/iceberg/demo_db/events"
  }'
```

预期第一命令返回 namespace json，第二命令返回 metadata-location 与表元数据。

```bash
curl -sS \
  "http://localhost:8181/api/catalog/v1/iceberg_catalog/namespaces/demo_db/tables" \
  -H "Authorization: Bearer $POLARIS_TOKEN"
```

预期返回 identifiers 含 demo_db.events。

### 4.5 客户端接入验证

在 Flink SQL 客户端执行。

```sql
CREATE CATALOG polaris WITH (
  'type' = 'iceberg',
  'catalog-impl' = 'org.apache.iceberg.rest.RESTCatalog',
  'uri' = 'http://polaris:8181/api/catalog',
  'credential' = '<CLIENT_ID>:<CLIENT_SECRET>',
  'scope' = 'PRINCIPAL_ROLE:ALL',
  'oauth2-server-uri' = 'http://polaris:8181/api/catalog/v1/oauth/tokens',
  'warehouse' = 'iceberg_catalog',
  's3.endpoint' = 'http://minio:9000',
  's3.access-key-id' = '<MINIO_AK>',
  's3.secret-access-key' = '<MINIO_SK>',
  's3.path-style-access' = 'true'
);
SHOW DATABASES;
```

预期命令成功，SHOW DATABASES 不报认证错误。

### 4.6 停止与重来

```bash
docker stop polaris
docker start polaris
```

元数据在 PG，容器重建不丢。

```bash
docker rm -f polaris
```

删容器后重新执行 3.4 即可。不要加 -v，本机未使用命名卷。

| 动作 | 数据安全 |
| --- | --- |
| stop / start | PG 元数据与 MinIO 数据全保留 |
| docker rm -f | 同上，容器配置需重新执行 docker run |
| 清空 polaris_schema | 只用于明确重置，执行前先备份 |

---

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器状态 | docker ps --filter name=polaris | 状态 Up，端口含 8181 与 8182 |
| 静态 IP | docker network inspect whd-net | polaris 为 172.30.0.4 |
| 元数据 schema | psql -d polaris_meta 查 polaris_schema.entities | 返回行数大于 0 |
| 服务健康 | curl http://localhost:8182/q/health/ready | 返回 status UP |
| 令牌签发 | 3.5 的 curl | 返回 json，含 access_token |
| Catalog 存在 | 4.3 的管理 API | 列表含 iceberg_catalog |
| 表已建 | 4.4 的 REST 调用 | identifiers 含 demo_db.events |
| 客户端接入 | 4.5 的 Flink SQL | CREATE CATALOG 成功，SHOW DATABASES 无认证错 |

---

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器起不来，报连不上 PG | URL 写了 localhost | 改为 host.docker.internal:5432 |
| bootstrap 报 schema 不存在 | 未建 polaris_schema | 执行 3.2 的 CREATE SCHEMA |
| bootstrap 报权限拒绝 | PG 用户缺 CREATE 权限 | 用超级用户授权或换账号 |
| 健康检查非 UP | 镜像拉取失败或配置错误 | docker logs polaris 查首行异常 |
| 令牌签发返回 401 | client_id 或 secret 错 | 复核 bootstrap 时的凭据，不写进文档 |
| 令牌返回 404 | realm 头或 realm 名不符 | 确认 realm 为 POLARIS |
| 建 Catalog 报命令不存在 | 镜像内无 polaris CLI | 改用 3.6 的管理 API 方式 |
| 建 Catalog 报 400 且无响应体 | allowedLocations 写成对象数组 | 改为字符串数组 |
| 建 Catalog 报 must not be null | 请求体缺 catalog 外层或路径缺尾斜杠 | 按 3.6 结构重写 |
| 建表报 Unable to load region | 容器缺 AWS_REGION | 重建容器加该变量 |
| 建表报 Unable to load credentials | 容器缺 AWS 凭据 | 重建容器加 AK 与 SK |
| 建表报 STS 403 | 未禁用凭证下发 | storageConfigInfo 设 stsUnavailable=true |
| Flink 连不上 Polaris | 容器不在 whd-net | 确认 Flink 与 polaris 同网络 |
| Flink 报 oauth2 警告 | 未显式配 oauth2-server-uri | 按 4.4 补上该参数 |
| 静态 IP 冲突 | .4 被临时容器占用 | docker network inspect 核对后释放 |
