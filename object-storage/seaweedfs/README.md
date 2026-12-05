# SeaweedFS 对象存储

> **一句话结论**：SeaweedFS 是 Go 实现的 S3 兼容对象存储，擅长海量小文件。本仓以单容器 mini 模式部署，与 MinIO、RustFS 并存，互不替换。

> **本文解决什么**：说明 SeaweedFS 的定位、版本基线、端口与目录约定。
>
> **适用谁**：想在本机验证湖仓对象存储底座替代方案的工程师。
>
> **读完能做什么**：确认 SeaweedFS 与已有对象存储的关系，进入对应教程完成部署与对象操作。
>
> **官方文档**：https://github.com/seaweedfs/seaweedfs/wiki

---

## 一、组件定位

SeaweedFS 由一个 weed 二进制提供多类服务。mini 模式把它们装进一个进程。

| 服务 | 回答什么 | 容器内端口 |
| --- | --- | --- |
| master | 元数据与卷分配的中枢 | 9333 |
| volume | 数据卷的存取 | 9340 |
| filer | 目录树元数据与 FUSE 挂载入口 | 8888 |
| S3 网关 | S3 协议入口 | 8333 |
| Admin UI | 带登录的图形管理台 | 23646 |
| WebDAV | WebDAV 文件入口 | 7333 |
| Iceberg REST | 表格式目录服务 | 8181 |

| 项 | 取值 |
| --- | --- |
| 版本 | 4.47 |
| 镜像 | chrislusf/seaweedfs:4.47 |
| 许可 | Apache 2.0 |
| 部署形态 | 单容器 mini 模式，接入 whd-net |
| 固定 IP | 172.30.0.23 |
| 宿主端口 | 18330、18331、18333、18335、18336 |
| 数据目录 | object-storage/seaweedfs/data |
| 凭据目录 | object-storage/seaweedfs/conf |

| 服务 | 容器内端口 | 宿主端口 | Web 界面与登录 |
| --- | --- | --- | --- |
| S3 网关 | 8333 | 18330 | 无界面，AK/SK 认证 |
| master | 9333 | 18331 | 集群面板，无登录 |
| volume | 9340 | 18333 | 无界面，只有状态接口 |
| filer | 8888 | 18335 | 文件浏览器，无登录 |
| Admin UI | 23646 | 18336 | 有，表单登录 |

容器内 gRPC 端口不映射宿主。容器间通信走 whd-net，用服务名加容器内端口。WebDAV 7333 与 Iceberg REST 8181 不映射宿主。宿主端口用独立段，避开 Kafbat UI 的 18080、SeaTunnel 的 18081、MinIO 的 9000 与 9001、RustFS 的 19000 与 19001。IP 按 code-wiki 分配基线取号：.5 至 .7 为 Paimon、Hudi、Delta 占号，RustFS 用 .22，SeaweedFS 顺延用 .23。

S3 身份共四项：anonymous 只读、admin 全权、reader 只读、writer 读写并带建桶权限。Admin UI 用管理员账号与只读账号登录。master UI 与 filer UI 保持无登录。

## 二、与 MinIO、RustFS 的关系

三套服务共用 S3 协议，不共用数据目录。

| 项 | MinIO | RustFS | SeaweedFS |
| --- | --- | --- | --- |
| 社区版状态 | 仓库已归档 | 活跃 | 活跃 |
| 许可 | AGPLv3 | Apache 2.0 | Apache 2.0 |
| 本仓角色 | 存量对象存储 | 试点对象存储 | 海量小文件与湖仓底座试点 |
| 数据目录 | object-storage/minio/data | object-storage/rustfs/volumes | object-storage/seaweedfs/data |

MinIO 迁移到 SeaweedFS 走 S3 API 复制。不要把 SeaweedFS 指向其他两套的数据目录。

## 三、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | 四类服务如何分工与协作 |
| 安装教程-mac.md | 怎么在 macOS 安装与验收 |
| 基本使用.md | 怎么建桶、传对象、看状态与备份 |

## 四、实测与边界

2026-12-05 在 macOS Docker Desktop 完成 mini 单容器部署实测。各服务健康接口、Admin UI 表单登录、reader 与 writer 权限边界、匿名只读边界、旧卷读取、whd-net 服务名互访、stop/start 持久化均验证通过。

S3 网关实现的是 S3 子集，不等同完整 AWS S3。Doris、Flink 接入 SeaweedFS 的链路未验证。多节点 master、卷复制、Erasure Coding 属于多机形态，单容器不涉及。
