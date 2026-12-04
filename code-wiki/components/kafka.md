# Kafka

## 1. 定位

流式消息总线，作为公共层的可选组件提供 topic 与消息能力。当前**只交付文档与编排，容器未启动**；不参与湖仓主链路。

## 2. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | kafka/ |
| 部署 | Docker Compose，name: kafka |
| 编排 | kafka/docker-compose.whd.yml |
| 镜像 | apache/kafka:4.3.2 |
| 模式 | KRaft 单节点，broker + controller 同进程（无 ZooKeeper） |
| 网络 | whd-net，别名 kafka |
| 端口 | 9092（宿主）/ 29092（内部）/ 9093（Controller，不映射） |
| 数据卷 | kafka/data:/var/lib/kafka/data |

## 3. 编排要点

| 参数 | 值 | 作用 |
| --- | --- | --- |
| name | kafka | Compose 项目名 = 组件名 |
| user | 0:0 | root 写宿主 bind mount，避免 uid 1000 无权限 |
| KAFKA_NODE_ID | 1 | 节点号，与投票名单一致 |
| KAFKA_PROCESS_ROLES | broker,controller | 单进程兼任两角色 |
| KAFKA_LISTENERS | INTERNAL://:29092,EXTERNAL://:9092,CONTROLLER://:9093 | 三个监听端点 |
| KAFKA_ADVERTISED_LISTENERS | INTERNAL://kafka:29092,EXTERNAL://localhost:9092 | 返回给客户端的地址 |
| KAFKA_INTER_BROKER_LISTENER_NAME | INTERNAL | broker 间走 29092 |
| KAFKA_CONTROLLER_LISTENER_NAMES | CONTROLLER | 控制器走 9093 |
| KAFKA_CONTROLLER_QUORUM_VOTERS | 1@kafka:9093 | 单节点投票名单 |
| KAFKA_LOG_DIRS | /var/lib/kafka/data | 数据落挂载卷 |
| 三个副本因子 / MIN_ISR | 全部 1 | 单节点必须降为 1，否则内置 topic 建不出来 |
| KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS | 0 | 免首次 rebalance 等待 |
| KAFKA_HEAP_OPTS | -Xms512m -Xmx512m | 限堆，避免挤占 Doris BE |

## 4. 启动与初始化

```bash
docker compose -f /Users/wenhuadong/docker/messaging/kafka/docker-compose.whd.yml up -d
docker compose -f /Users/wenhuadong/docker/messaging/kafka/docker-compose.whd.yml ps
docker inspect kafka --format '{{.State.Health.Status}}'
```

首次启动镜像会自动格式化数据目录并写入 meta.properties，随 bind mount 保留，容器重建不会重复格式化。

```bash
docker exec kafka sh -c 'ls -la /var/lib/kafka/data | head -20'
docker logs kafka 2>&1 | grep -E 'formatted|started' | tail -10
```

## 5. 地址判据

| 客户端位置 | bootstrap.servers | 说明 |
| --- | --- | --- |
| 宿主机 | localhost:9092 | 连宿主映射端口 |
| kafka 容器自身 | localhost:9092 | 连 EXTERNAL listener |
| 同网络容器 | kafka:29092 | 连 INTERNAL listener |
| 同网络容器写 host.docker.internal:9092 | 失败 | 元数据返回 localhost:9092 后指向自身 |

## 6. 验证

```bash
# 1 容器状态
docker compose -f /Users/wenhuadong/docker/messaging/kafka/docker-compose.whd.yml ps

# 2 本机 CLI
docker exec kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --list

# 3 同网络容器（复用同一镜像，不引入新镜像）
docker run --rm --network whd-net \
  --entrypoint /opt/kafka/bin/kafka-broker-api-versions.sh \
  apache/kafka:4.3.2 --bootstrap-server kafka:29092 | head -5

# 4 收发冒烟（临时 topic，用完即删）
docker exec kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create \
  --topic _whd_smoke --partitions 1 --replication-factor 1
printf 'whd-kafka-smoke\n' | docker exec -i kafka \
  /opt/kafka/bin/kafka-console-producer.sh \
  --bootstrap-server localhost:9092 --topic _whd_smoke
docker exec kafka /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 --topic _whd_smoke \
  --from-beginning --timeout-ms 8000
docker exec kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --delete --topic _whd_smoke

# 5 网络归属
docker network inspect whd-net \
  --format '{{range .Containers}}{{.Name}} | {{.IPv4Address}}{{println}}{{end}}'
```

交付时 topic 列表必须为空：业务 topic 属于项目阶段。

## 7. 基本操作

覆盖：

- topic 列出 / 描述 / 创建 / 增分区 / 删除；
- 控制台生产与消费、一次性冒烟流程；
- 消费者组列出 / 描述 / 重置位点 / 删除；
- 配置查看与日志诊断。

## 8. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 启动后退出，副本因子不满足 | 单节点用了默认副本因子 3 | 核对三个副本因子变量均为 1 |
| 本机客户端连上后立刻断 | advertised 写成 kafka:29092 | EXTERNAL 改回 localhost:9092 |
| 同网络容器 Connection refused | 客户端写了 localhost:9092 | 改用 kafka:29092 |
| 数据目录无写权限 | bind mount 与容器 uid 不匹配 | 保留 user: "0:0" |
| healthcheck 一直 unhealthy | CLI 路径与镜像不符 | 复核 /opt/kafka/bin 并同步编排 |
| 镜像拉取超时 / manifest unknown | Docker Hub 直连超时，加速站缺 tag | 用完整仓库路径拉同 tag 后 docker tag |
| 交付时 topic 列表非空 | 冒烟 topic 未删 | 删除 _whd_smoke |
