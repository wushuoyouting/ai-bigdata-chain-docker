# Garage 对象存储

> **一句话结论**：Garage 是 Deuxfleurs 用 Rust 实现的轻量 S3 兼容对象存储，主打跨机房多副本。本仓以单容器 single-node 模式部署，与 MinIO、RustFS、SeaweedFS 并存，互不替换。

> **本文解决什么**：说明 Garage 的定位、版本基线、端口与目录约定。
>
> **适用谁**：想在本机验证湖仓对象存储底座替代方案的工程师。
>
> **读完能做什么**：确认 Garage 与已有对象存储的关系，进入对应教程完成部署与对象操作。
>
> **官方文档**：https://garagehq.deuxfleurs.fr

---

## 一、组件定位

| 项 | 取值 |
| --- | --- |
| 版本 | v2.6.0，2026-11-25 发布 |
| 镜像 | dxflrs/garage:v2.6.0，多架构含 arm64，约 28 MB |
| 许可 | AGPLv3 |
| 部署形态 | 单容器 single-node 模式，接入 whd-net |
| 固定 IP | 172.30.0.24 |
| 宿主端口 | 19390（S3 API）、19393（管理界面） |
| 数据目录 | object-storage/garage/data |
| 配置目录 | object-storage/garage/conf |

镜像基于 scratch 构建，容器内没有 shell。命令行操作通过 docker exec garage /garage 调用。

| 服务 | 容器内端口 | 宿主端口 | 界面 |
| --- | --- | --- | --- |
| S3 API | 3900 | 19390 | 无，只有 API |
| 节点间 RPC | 3901 | 不映射 | 单节点自通 |
| 静态网站 | 3902 | 不启用 | 本仓不使用 |
| Admin API 与 Web 界面 | 3903 | 19393 | 有，集群管理面板 |

容器内 gRPC 端口 3901 不映射宿主。容器间通信走 whd-net，用服务名加容器内端口。宿主端口避开 MinIO 的 9000 与 9001、RustFS 的 19000 与 19001、SeaweedFS 的 18330 段。IP 按 code-wiki 分配基线顺延取号：RustFS 用 .22，SeaweedFS 用 .23，Garage 用 .24。

## 二、与既有对象存储的关系

四套服务共用 S3 协议，不共用数据目录。

| 项 | MinIO | RustFS | SeaweedFS | Garage |
| --- | --- | --- | --- | --- |
| 社区版状态 | 仓库已归档 | 活跃 | 活跃 | 活跃，v1.x 已停更 |
| 许可 | AGPLv3 | Apache 2.0 | Apache 2.0 | AGPLv3 |
| 本仓角色 | 存量对象存储 | 试点对象存储 | 海量小文件试点 | 轻量多副本试点 |
| 数据目录 | object-storage/minio/data | object-storage/rustfs/volumes | object-storage/seaweedfs/data | object-storage/garage/data |

MinIO 迁移到 Garage 走 S3 API 复制。不要把 Garage 指向其他三套的数据目录。

## 三、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | 集群模型、数据布局与兼容边界 |
| 安装教程-mac.md | 怎么在 macOS 安装与验收 |
| 基本使用.md | 怎么建桶、授权、传对象与看管理界面 |

## 四、实测与边界

2026-12-05 在 macOS Docker Desktop 完成单容器部署实测。健康接口、garage status、默认桶与密钥自动创建、mc 建桶与对象读写回读一致、匿名访问拒绝、whd-net 服务名互访、mc 镜像复制、stop/start 持久化均验证通过。

v2 起旧参数 replication_mode 已删除，副本数写 replication_factor。S3 实现是子集，无 versioning 与 Object Lock，桶授权只走密钥模型，region 固定写 garage。Doris、Flink 接入 Garage 的链路未验证。多节点部署与跨机房复制属多机形态，单容器不涉及。
