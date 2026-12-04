# 附录 A · 完整自检脚本

> 来源：全局基线（逐字收录，仅补充说明）。脚本**只读**，不启动、不修改任何容器与文档。
>
> **已知差异**：根目录 验证清单.md / 修复清单.md 当前不存在，因此 A 组「验收判据基线」「修复项基线」两项会 FAIL；它们不属于本 Wiki 要覆盖的 4 份根文档范围。若需 FAIL 合计: 0，先恢复这两份文件，或删除对应两行断言。

## 1. 完整脚本

```bash
#!/usr/bin/env bash
BASE=/Users/wenhuadong/docker
fail=0
ok() { printf '  PASS  %s\n' "$1"; }
no() { printf '  FAIL  %s\n' "$1"; fail=$((fail + 1)); }
t()  { if eval "$2" >/dev/null 2>&1; then ok "$1"; else no "$1"; fi; }

echo "== A 文档与配置基线（必须全 PASS）=="
t "全局组件地图"       "test -f '$BASE/README.md'"
t "本配置准则"         "test -f '$BASE/配置准则.md'"
t "整体安装要求"       "test -f '$BASE/00-整体安装要求.md'"
t "验收判据基线"       "test -f '$BASE/验证清单.md'"
t "修复项基线"         "test -f '$BASE/修复清单.md'"
for c in doris minio flink dolphinscheduler superset starrocks; do
  t "$c/README.md"     "test -f '$BASE/$c/README.md'"
done
t "Doris 编排文件"     "test -f '$BASE/doris/docker-compose.whd.yml'"
t "Doris 配置三件套"   "test -f '$BASE/doris/conf/fe.conf' && test -f '$BASE/doris/conf/be.conf' && test -f '$BASE/doris/conf/entry_point.sh'"
t "compose 语法"       "docker compose -f '$BASE/doris/docker-compose.whd.yml' config -q"
t "项目名=组件名"       "grep -qx 'name: doris' '$BASE/doris/docker-compose.whd.yml'"
t "DS 编排文件"        "test -f '$BASE/dolphinscheduler/conf/docker-compose.whd.yml'"
t "DS env 配置"        "test -f '$BASE/dolphinscheduler/conf/dolphinscheduler.env'"
t "DS 根目录无旧编排"  "! test -f '$BASE/dolphinscheduler/docker-compose.whd.yml'"
t "DS compose 语法"    "docker compose -f '$BASE/dolphinscheduler/conf/docker-compose.whd.yml' config -q"
t "DS 项目名=组件名"    "grep -qx 'name: dolphinscheduler' '$BASE/dolphinscheduler/conf/docker-compose.whd.yml'"
t "DS 初始化 SQL"      "test -f '$BASE/dolphinscheduler/sql/dolphinscheduler_postgresql.sql'"
t "entry_point.sh 语法" "bash -n '$BASE/doris/conf/entry_point.sh'"
t "旧编排未被覆盖"     "test -f '$BASE/doris/docker-compose.yml'"

echo "== B 运行环境就绪（未启动阶段允许 FAIL）=="
t "whd-net 已创建"     "docker network inspect whd-net"
t "whd-net 子网正确"   "docker network inspect whd-net 2>/dev/null | grep -q '172.30.0.0/24'"
t "Doris FE 运行中"    "docker ps --format '{{.Names}}' | grep -qx doris-fe"
t "Doris BE 运行中"    "docker ps --format '{{.Names}}' | grep -qx doris-be"
t "DS 运行中"          "docker ps --format '{{.Names}}' | grep -qx ds-standalone"
t "MinIO 运行中"       "docker ps --format '{{.Names}}' | grep -qx minio"
t "Flink JM 运行中"    "docker ps --format '{{.Names}}' | grep -qx flink-jobmanager"
t "Flink TM 运行中"    "docker ps --format '{{.Names}}' | grep -qx flink-taskmanager"
t "Superset 运行中"    "docker ps --format '{{.Names}}' | grep -qx superset"
t "StarRocks 运行中"   "docker ps --format '{{.Names}}' | grep -qx starrocks"

echo "== C 组件链路就绪（只读，项目开工前复核）=="
JARS="paimon-flink.jar flink-doris-connector.jar flink-s3-fs-hadoop.jar paimon-s3.jar hadoop-hdfs-client.jar hadoop-mapreduce-client-core.jar"
for c in flink-jobmanager flink-taskmanager; do
  t "$c 六个 jar 齐备" "docker exec $c sh -c 'for j in $JARS; do test -f /opt/flink/lib/\$j || exit 1; done'"
done
t "BE 能解析 MinIO"         "docker exec doris-be getent hosts minio"
t "FE 能解析 MinIO"         "docker exec doris-fe getent hosts minio"
t "DS 能解析 Doris FE"      "docker exec ds-standalone getent hosts doris-fe"
t "Superset 能解析 Doris FE" "docker exec superset getent hosts doris-fe"
t "Flink 能解析 Doris FE"   "docker exec flink-jobmanager getent hosts doris-fe"
t "Superset 能解析 StarRocks" "docker exec superset getent hosts starrocks"
t "Flink SQL Client 可用"   "printf 'SHOW CATALOGS;\nQUIT;\n' | docker exec -i flink-jobmanager /opt/flink/bin/sql-client.sh embedded | grep -q default_catalog"

echo "----"
echo "FAIL 合计: ${fail}"
echo "说明: B 组在组件尚未启动时失败属正常；新增 4 项（minio / flink-jobmanager / flink-taskmanager / superset）在对应容器未启动前 FAIL 属预期，7 个安装项目全部验收后应 FAIL 合计 0（00-整体安装要求.md 第 9.2 节）。2026-11-14 补 StarRocks 两项（运行中 / DNS），StarRocks 停机期 FAIL 属预期。C 组是项目开工前的组件链路只读复核，不创建任何业务资源；链路跑通后应全 PASS（2026-11-11 实测）"
```

## 2. 判据

| 组 | 目的 | 何时应全 PASS |
| --- | --- | --- |
| A 文档与配置基线 | 根文档、6 份组件 README、Doris/DS 编排、配置三件套、Compose 语法、项目名、脚本语法 | 任何时候；不 PASS 即文档或配置缺失 |
| B 运行环境就绪 | whd-net 与常驻容器是否运行（含 StarRocks；Kafka 启动后加入） | 安装完成后 |
| C 组件链路就绪 | 六个 jar、容器间 DNS、Flink SQL Client | 链路跑通后（项目开工前只读复核） |

输出 FAIL 合计: 0 才算全绿；B 组在组件未启动时 FAIL 属预期，不误判为安装失败。

## 3. 脚本依赖的基线文件

| 检查对象 | 路径 |
| --- | --- |
| 根文档 | README.md、配置准则.md、00-整体安装要求.md；验证清单.md / 修复清单.md 当前不存在（见文首说明） |
| 组件手册 | {doris,minio,flink,dolphinscheduler,superset,starrocks}/README.md |
| Doris | doris/docker-compose.whd.yml、doris/conf/{fe.conf,be.conf,entry_point.sh}、doris/docker-compose.yml |
| DolphinScheduler | dolphinscheduler/conf/{docker-compose.whd.yml,dolphinscheduler.env}、dolphinscheduler/sql/dolphinscheduler_postgresql.sql |

> 这些路径与当前仓库布局一致。若未来把文档迁入 code-wiki，A 组的 test -f 路径需要同步调整；调整前先更新本节与 [06-配置基线与例外](../06-配置基线与例外.md)。

## 4. 网段冲突检查

来源：全局基线。新增网络或改子网前执行：

```bash
for n in $(docker network ls --format '{{.Name}}'); do
  docker network inspect "$n" --format '{{range .IPAM.Config}}{{println .Subnet}}{{end}}' 2>/dev/null
done | sort -u
```

要求 172.30.0.0/24 不与现有网段冲突；已知网段包括 172.17 bridge、172.19 chainnet、172.20.80 doris-network、172.24 afnet。

## 5. 用法

把本附录代码块复制到本机 selfcheck.sh，再执行：

```bash
bash /Users/wenhuadong/docker/selfcheck.sh
```

> 脚本只读；不需要 sudo。不要把它接入开机启动或定时任务，避免在组件未启动时产生误报。
