# RustFS 对象存储

> **一句话结论**：RustFS 是 Rust 实现的 S3 兼容对象存储。本仓以单容器方式部署，与 MinIO 并存，不替换原数据目录。

> **本文解决什么**：说明 RustFS 的定位、版本基线、端口与目录约定。
>
> **适用谁**：想在本机验证 Apache 2.0 对象存储替代方案的工程师。
>
> **读完能做什么**：确认 RustFS 与 MinIO 的关系，进入对应教程完成部署与对象操作。
>
> **官方文档**：https://docs.rustfs.com/

---

## 一、组件定位

RustFS 提供对象存储服务。它通过 S3 API 接收对象读写请求。

本仓把 RustFS 当作新访问入口。已有 MinIO 数据继续保留。

| 项 | 取值 |
| --- | --- |
| 版本 | 1.0.7 |
| 镜像 | rustfs/rustfs:1.0.7 |
| 许可 | Apache 2.0 |
| 部署形态 | 单容器，接入 whd-net |
| 固定 IP | 172.30.0.22 |
| S3 API 宿主端口 | 19000 |
| 控制台宿主端口 | 19001 |
| 容器内端口 | 9000 与 9001 |
| 数据目录 | object-storage/rustfs/volumes |

宿主端口避开 MinIO 的 9000 与 9001。固定 IP 按 code-wiki 的 whd-net 分配基线取号：.2 至 .21 已登记给常驻组件或表格式逻辑项，新常驻组件从 .22 起取号。RustFS 取 .22。容器内端口保持官方默认。

## 二、与 MinIO 的关系

RustFS 与 MinIO 共用 S3 协议，不共用数据目录。

| 项 | MinIO | RustFS |
| --- | --- | --- |
| 社区版状态 | 仓库已归档 | 活跃 |
| 许可 | AGPLv3 | Apache 2.0 |
| 本仓角色 | 存量对象存储 | 新增试点对象存储 |
| 数据迁移 | 源端 | 目标端 |
| 数据目录 | object-storage/minio/data | object-storage/rustfs/volumes |

迁移走 S3 API，把对象从 MinIO 复制到 RustFS。不要把 RustFS 指向 MinIO 数据目录。

## 三、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | RustFS 如何兼容性接入湖仓 |
| 安装教程-mac.md | 怎么在 macOS 安装与验收 |
| 基本使用.md | 怎么建桶、传对象与迁移数据 |

## 四、实测与边界

2026-12-04 在 macOS Docker Desktop 完成单容器部署实测。健康接口、控制台登录、whd-net 服务名互访、mc 建桶与对象读写、MinIO 迁移复制均验证通过。

RustFS 实现经过测试的 S3 子集，不等于完整复刻 AWS S3。ACL、桶访问日志与 POST Object 表单上传存在兼容边界。

本机 Polaris 当前按 MinIO 无 STS 配置。RustFS 的 STS 能力需单独验证后，再调整 Polaris 凭证下发设置。Doris、Flink、ClickHouse 接入 RustFS 的链路未验证。
