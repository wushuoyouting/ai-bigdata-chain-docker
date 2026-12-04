# StarRocks

## 1. 定位

与 Doris 同类的 OLAP 引擎，当前作为**备选 / 并行分析组件**。采用 allin1 单容器（FE + BE 同进程容器），**容器已创建并运行，固定 IP .9**。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | starrocks/ |
| 部署 | 单条 docker run，不用 Compose |
| 镜像 | starrocks/allin1-ubuntu:4.1.7（本机 5.17GB） |
| 架构 | linux/amd64，本机 arm64 需 --platform linux/amd64 |
| 网络 | whd-net，别名 starrocks |
| 固定 IP | 172.30.0.10（静态固定，避让 Doris FE 保留的 .8；首个落地实例 E-10，现已升格为全组件基线） |
| hostname | 固定 starrocks |
| 内存 | --memory=8g，FE 堆降到 2G，BE mem_limit = 2G |
| 数据卷 | volumes/fe/meta、volumes/be/storage |

> 该 tag 指向 OCI 多架构索引，docker image inspect 的 Config / Architecture / Os 为空属正常；架构用 docker run --rm ... uname -m 判读。

## 3. 端口规划

| 容器内部 | 宿主 | 用途 |
| --- | --- | --- |
| 9030 | 19030 | FE MySQL 协议 |
| 8030 | 18030 | FE HTTP / Web UI / Stream Load |
| 8040 | 18040 | BE HTTP / BE Web |
| 9020 / 9010 / 9050 / 9060 / 8060 / 9070 | 不映射 | FE RPC/edit log、BE 心跳/服务/brpc/starlet |

## 4. 配置准备

先从镜像取出默认 conf，再改三处：

```bash
cd /Users/wenhuadong/docker/starrocks
mkdir -p conf volumes/fe/meta volumes/be/storage

docker create --name sr-conf-probe --platform linux/amd64 \
  starrocks/allin1-ubuntu:4.1.7
docker cp sr-conf-probe:/data/deploy/starrocks/fe/conf/fe.conf ./conf/fe.conf
docker cp sr-conf-probe:/data/deploy/starrocks/be/conf/be.conf ./conf/be.conf
docker rm sr-conf-probe

sed -i '' 's/-Xmx8192m/-Xmx2048m/' conf/fe.conf
printf 'priority_networks = 127.0.0.1/32\n' >> conf/fe.conf
printf 'priority_networks = 127.0.0.1/32\nmem_limit = 2G\n' >> conf/be.conf
```

| 改动 | 原因 |
| --- | --- |
| -Xmx2048m | 镜像默认 8G，16G 本机会挤掉 Doris BE |
| priority_networks = 127.0.0.1/32 | 镜像 director/run.sh 用 127.0.0.1 完成 BE 注册与 bootstrap；预置后 entrypoint 不再追加 |
| mem_limit = 2G | 固定 BE 进程内存上限 |

两份 conf 必须**可写挂载**（E-09），否则 entrypoint 追加配置时报 Read-only file system。

## 5. 启动

```bash
docker run -d \
  --name starrocks \
  --hostname starrocks \
  --platform linux/amd64 \
  --network whd-net --network-alias starrocks \
  --ip 172.30.0.10 \
  -p 19030:9030 -p 18030:8030 -p 18040:8040 \
  --memory=8g \
  -v /Users/wenhuadong/docker/starrocks/conf/fe.conf:/data/deploy/starrocks/fe/conf/fe.conf \
  -v /Users/wenhuadong/docker/starrocks/conf/be.conf:/data/deploy/starrocks/be/conf/be.conf \
  -v /Users/wenhuadong/docker/starrocks/volumes/fe/meta:/data/deploy/starrocks/fe/meta \
  -v /Users/wenhuadong/docker/starrocks/volumes/be/storage:/data/deploy/starrocks/be/storage \
  --health-cmd /data/deploy/health_check.sh \
  --health-interval 30s --health-timeout 10s \
  --health-start-period 180s --health-retries 5 \
  starrocks/allin1-ubuntu:4.1.7
```

改过 root 口令后重建容器，必须带 -e MYSQL_PWD="$SR_ROOT_PWD"，否则 director/run.sh 的 bootstrap 会报 Password error。

## 6. 装后验证

| 视角 | 命令 | 判据 |
| --- | --- | --- |
| 容器状态 | docker ps --filter name=starrocks | Up，端口映射正确 |
| 健康 | docker inspect --format '{{.State.Health.Status}}' starrocks | healthy |
| 日志 | docker logs --tail 100 starrocks | 无 FE/BE 反复重启 |
| 容器内 HTTP | docker exec starrocks curl -fsS http://127.0.0.1:8030/api/health | 健康内容 |
| 本机 HTTP | curl -fsS http://localhost:18030/api/health | 健康内容 |
| 本机 MySQL | mysql -h127.0.0.1 -P19030 -uroot -e 'show frontends\G' | FE Alive=true |
| BE 注册 | docker exec starrocks mysql -h127.0.0.1 -P9030 -uroot -e 'show backends\G' | Alive=true |
| 同网络 DNS | docker exec superset getent hosts starrocks | 解析到 172.30.0.10 |
| 持久化 | stop → start 后重做 HTTP / BE | 结果不变 |
| 公共性 | show databases; | 无业务库 |

## 7. 地址判据

| 视角 | MySQL 协议 | FE HTTP | BE HTTP |
| --- | --- | --- | --- |
| 本机 | 127.0.0.1:19030 | http://localhost:18030 | http://localhost:18040 |
| 同网络容器 | starrocks:9030 | http://starrocks:8030 | http://starrocks:8040 |
| 容器内 | 127.0.0.1:9030 | http://127.0.0.1:8030 | http://127.0.0.1:8040 |

## 8. 硬约束

1. **hostname 固定 starrocks**：FE 元数据记录 hostname，改名后 FE 拒绝启动；
2. **conf 可写**（E-09）；
3. **只挂 fe/meta 与 be/storage**，不挂整个部署目录；
4. **amd64 模拟**：启动带 --platform linux/amd64；
5. **宿主端口避让 Doris**：只改 -p 左侧，容器内部端口不变。

## 9. 排障要点

| 现象 | 根因 | 处理 |
| --- | --- | --- |
| inspect 返回空 Config / Size 3617 | tag 是多架构索引 | 用 uname -m 与 image ls 判读 |
| exec format error / 启动极慢 | amd64 跑在 arm64 | 带 --platform linux/amd64 |
| bind: address already in use | 宿主端口与 Doris 撞车 | 只改宿主侧端口 |
| Exit 137 / FE 反复重启 | FE 8G + BE 吃满 16G | 降堆、mem_limit、--memory、分时启动 |
| Read-only file system | conf 用了 :ro | 改可写（E-09） |
| 本机通、同网络容器 starrocks:9030 不通 | priority_networks=127.0.0.1/32 时 FE 只绑 loopback | 先确认容器在 whd-net；再从同网络容器用容器 IP 试连；仍不通再评估调整 priority_networks（改动前备份 conf 与 meta） |
| FE 报 hostname mismatch | 重建时 hostname 变了 | 固定 --hostname starrocks |
| 改口令后 director 报 Password error | 重建缺 MYSQL_PWD | 补 -e MYSQL_PWD 或恢复空口令 |
| 宿主发起 Stream Load 307 指向 127.0.0.1:8040 | BE 以 loopback 注册 | 在容器内发起，或改用 INSERT |
| 容器之间连不上 | 写了 localhost 或容器 IP | 用别名 starrocks |
