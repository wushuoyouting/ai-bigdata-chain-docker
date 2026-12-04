# RustFS 本地实践文档

> 官方中文教程：暂无。官方文档：https://docs.rustfs.com/

# RustFS 对象存储

> **一句话结论**：RustFS 是 Rust 实现的 S3 兼容对象存储。本仓以单容器方式部署，与 MinIO 并存，不替换原数据目录。

> **本文解决什么**：说明 RustFS 的定位、版本基线、端口与目录约定。本文为草案，命令尚未实测。
>
> **适用谁**：想在本机验证 Apache 2.0 对象存储替代方案的工程师。
>
> **读完能做什么**：确认 RustFS 与 MinIO 的关系，进入对应教程完成部署与对象操作。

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
| S3 API 宿主端口 | 19000 |
| 控制台宿主端口 | 19001 |
| 容器内端口 | 9000 与 9001 |
| 数据目录 | object-storage/rustfs/volumes |

宿主端口避开 MinIO 的 9000 与 9001。容器内端口保持官方默认。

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

## 四、边界

RustFS 实现经过测试的 S3 子集，不等于完整复刻 AWS S3。ACL、桶访问日志与 POST Object 表单上传存在兼容边界。

本机 Polaris 当前按 MinIO 无 STS 配置。RustFS 的 STS 能力需单独验证后，再调整 Polaris 凭证下发设置。

本目录文档为草案。安装与验收尚未在本机执行。
