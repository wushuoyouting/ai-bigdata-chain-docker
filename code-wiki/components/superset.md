# Superset

## 1. 定位

BI 可视化层：通过 MySQL 协议连接 doris-fe:9030，查询 ADS 结果表并构建看板。公共层只保证「服务可登录、驱动可用、网络可达」，不建数据源与看板。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | superset/ |
| 部署 | 单条 docker run |
| 镜像 | apache/superset:4.1.4 |
| 网络 | whd-net，别名 superset，固定 IP 172.30.0.17 |
| 端口 | 8088 → 8088 |
| 数据卷 | superset/home:/app/superset_home |
| 元数据库 | 容器内默认 SQLite（不额外起 PG） |

## 3. 必做三件事

1. **固定 SUPERSET_SECRET_KEY**：不设会每次启动随机生成，重启后登录态与加密凭据失效；
2. **三步初始化**：db upgrade → create-admin → init；
3. **确认 MySQL 驱动**：import pymysql 成功；缺则 pip install PyMySQL。

## 4. 启动

```bash
mkdir -p /Users/wenhuadong/docker/bi/superset/home
set -a; . /Users/wenhuadong/docker/bi/superset/.env; set +a

docker run -d \
  --name superset \
  --network whd-net --network-alias superset \
  --ip 172.30.0.17 \
  -p 8088:8088 \
  -e SUPERSET_SECRET_KEY="$SUPERSET_SECRET_KEY" \
  -e TALISMAN_ENABLED='False' \
  -v /Users/wenhuadong/docker/bi/superset/home:/app/superset_home \
  "apache/superset:$SUPERSET_TAG"
```

| 参数 | 说明 |
| --- | --- |
| SUPERSET_SECRET_KEY | openssl rand -base64 42 生成一次并长期复用 |
| TALISMAN_ENABLED=False | 本机 HTTP，不关会被重定向到 HTTPS |
| superset/home | SQLite 元数据、配置、pip 用户包都落在这里 |

## 5. 初始化

```bash
docker exec -it superset superset db upgrade
docker exec -it superset superset fab create-admin \
  --username admin --firstname Admin --lastname Admin \
  --email admin@example.local --password '<SUPERSET_ADMIN_PWD>'
docker exec -it superset superset init
```

新版若报 No such command，改用 flask fab create-admin，参数不变。

## 6. 数据源（项目阶段动作）

公共层不建数据源。项目阶段 URI 形态：

```text
mysql+pymysql://<FE_USER>:<FE_PWD>@doris-fe:9030/game_db?charset=utf8mb4
```

| 片段 | 说明 |
| --- | --- |
| mysql+pymysql:// | 用 PyMySQL 走 MySQL 协议 |
| doris-fe | 容器内别名，不是 localhost |
| 9030 | FE 的**容器内部** MySQL 协议端口 |
| &lt;FE_PWD&gt; | Doris root@% 非空口令；特殊字符需 URL 编码 |

## 7. MySQLdb

现象：数据源测试连接通过，但**建数据集**报 500 No module named 'MySQLdb'。

原因：Superset 的 db_engine_specs/mysql.py 在类型探测时硬 import MySQLdb，与所用驱动（pymysql）无关；本机 slim 镜像装不上 mysqlclient。

处理：在挂载卷的用户站点放一个极简 shim：

```text
/app/superset_home/.local/lib/python3.10/site-packages/MySQLdb.py
```

```python
import sys, types
import pymysql.constants as _pcc
constants = types.ModuleType('MySQLdb.constants')
class FIELD_TYPE: pass
for k in dir(_pcc.FIELD_TYPE):
    if not k.startswith('_'):
        setattr(FIELD_TYPE, k, getattr(_pcc.FIELD_TYPE, k))
constants.FIELD_TYPE = FIELD_TYPE
sys.modules['MySQLdb.constants'] = constants
```

该文件随挂载卷持久化：stop/start 不丢；只有清空 superset/home/* 才需重放。

## 8. 验证

```bash
curl -fsS http://localhost:8088/healthcheck            # OK
docker exec superset python -c 'import pymysql; print("pymysql ok")'
docker exec superset sh -c 'getent hosts doris-fe'     # 解析到 172.30.0.8
docker run --rm --network whd-net busybox:1.36 \
  sh -c 'nc -zv doris-fe 9030'                          # open
```

stop/start 后管理员与 SECRET_KEY 应仍有效，无需重新初始化。

## 9. 与其他组件的关系

| 方向 | 用途 |
| --- | --- |
| Superset → Doris FE 9030 | 查询 ADS 表 |
| Superset → 宿主浏览器 8088 | UI |

## 10. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| exec format error / 容器立刻退出 | arm64 拉了 amd64 专属镜像 | 选 -arm tag 或 DOCKER_DEFAULT_PLATFORM=linux/amd64 |
| 浏览器跳 HTTPS | Talisman 强制安全头 | TALISMAN_ENABLED=False |
| 每次重启要重新登录、凭据失效 | SECRET_KEY 未固定 | 固定长随机串 |
| Can't connect to MySQL server on 'doris-fe' | 别名未生效 / FE 未接网络 / 端口错 | getent hosts；用容器内部 9030 |
| 把端口写成宿主映射端口 | 容器内访问不走宿主映射 | 用容器内部端口 |
| No module named pymysql | 镜像未带驱动 | pip install PyMySQL → restart |
| 建数据集 500 No module named 'MySQLdb' | 硬 import MySQLdb | 放 shim（E-07） |
| pip install 后重启又没了 | 改动在容器可写层，rm 会丢 | 用 stop/start |
| 密码含 @ / : / # 导致 URI 解析错 | 未 URL 编码 | %40 / %3A，或换演示账号 |
| SHOW TABLES 为空 | 项目 SQL 未跑 / 库名不对 | 先跑建模脚本；确认 game_db |
| 初始化很久没反应 | amd64 模拟 + 首次 db upgrade | 等几分钟看日志 |
| 本机内存被吃满、BE 被杀 | Superset 最吃内存 | 看板配完 docker stop superset |
