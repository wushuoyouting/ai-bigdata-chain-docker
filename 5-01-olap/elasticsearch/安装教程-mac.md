# 安装教程

> **本文为草案**：命令按官方镜像约定整理，命令尚未实测。版本以官方发布页为准。

本文是 macOS 与 Docker Desktop 的 Elasticsearch 单节点安装流程。容器接入 whd-net。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Docker | Docker Desktop 已安装 |
| 镜像 | docker.elastic.co/elasticsearch/elasticsearch:待确认 |
| 版本 | 待确认 |
| 宿主端口 | 9200,9300 |
| 数据目录 | 5-01-olap/elasticsearch/volumes |

## 二、安装前复核

① 确认 Docker 运行。

```bash
docker ps >/dev/null 2>&1 && echo ok
```

预期输出：ok。

② 确认网络存在。

```bash
docker network inspect whd-net >/dev/null 2>&1 && echo ok
```

预期输出：ok。

③ 查询端口占用。

```bash
lsof -nP -iTCP:9200 -iTCP:9300 -sTCP:LISTEN
```

预期输出：无行。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 5-01-olap/elasticsearch/volumes
```

预期输出：无报错。

### 3.2 启动容器

```bash
docker run -d \
  --name elasticsearch \
  --restart unless-stopped \
  --network whd-net \
  -p 9200:9200 \
  -v "$(pwd)/5-01-olap/elasticsearch/volumes:/data" \
  docker.elastic.co/elasticsearch/elasticsearch:待确认 \
  --data-dir /data
```

预期输出：容器 ID。

## 四、启动与验证

```bash
docker ps --filter name=elasticsearch --format '{{.Names}}\t{{.Status}}'
```

预期输出：容器名与 Up 状态。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps | 状态为 Up |
| 网络接入 | docker inspect | 包含 whd-net |
| 目录挂载 | docker inspect | 数据目录已挂载 |
| 端口映射 | docker ps | 端口已映射 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动失败 | 镜像版本不匹配 | 核对官方发布页 |
| 端口冲突 | 宿主端口占用 | 改用空闲端口 |
| 数据目录错误 | 挂载路径写错 | 从项目根目录重建 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。

