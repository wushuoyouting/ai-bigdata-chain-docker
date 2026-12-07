#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "用法: $0 <flink-sql|seatunnel-conf> <配置文件路径>" >&2
  exit 1
fi

TYPE="$1"
FILE="$2"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

load_env() {
  if [ -f "$1" ]; then
    set -a
    . "$1"
    set +a
  fi
}

load_env "$ROOT/1-02-object-storage/minio/.env"
load_env "$ROOT/3-03-scheduling/dolphinscheduler/conf/dolphinscheduler.env"
load_env "$ROOT/5-01-olap/doris/.env"
load_env "$ROOT/4-01-table-formats/iceberg/.env"

MYSQL_PWD="${SPRING_DATASOURCE_PASSWORD:-}"
DORIS_PWD="${FE_ADMIN_PWD:-}"
JDBC_PWD="${ICEBERG_JDBC_PWD:-}"
export MYSQL_PWD DORIS_PWD JDBC_PWD MINIO_AK MINIO_SK

SQL_VARS='${MINIO_AK},${MINIO_SK}'
CONF_VARS='${MYSQL_PWD},${DORIS_PWD},${JDBC_PWD},${MINIO_AK},${MINIO_SK}'

case "$TYPE" in
  flink-sql)
    if [ ! -f "$ROOT/$FILE" ]; then
      echo "SQL 文件不存在: $FILE" >&2
      exit 1
    fi
    envsubst "$SQL_VARS" < "$ROOT/$FILE" \
      | docker exec -i flink /opt/flink/bin/sql-client.sh embedded
    ;;
  seatunnel-conf)
    if [ ! -f "$ROOT/$FILE" ]; then
      echo "配置文件不存在: $FILE" >&2
      exit 1
    fi
    envsubst "$CONF_VARS" < "$ROOT/$FILE" \
      | docker exec -i seatunnel sh -c '
          set -e
          cat > /tmp/.seatunnel-job.conf
          trap "rm -f /tmp/.seatunnel-job.conf" EXIT
          /opt/seatunnel/bin/seatunnel.sh -m local -c /tmp/.seatunnel-job.conf
        '
    ;;
  *)
    echo "未知类型: $TYPE" >&2
    exit 1
    ;;
esac
