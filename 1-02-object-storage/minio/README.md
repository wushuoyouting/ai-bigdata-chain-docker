# 对象存储

> 本文给出 MinIO 的导航、定位、版本基线、端口目录、凭据边界、文档清单与实测边界。
>
> 适用对象：在本机湖仓链路中使用 S3 兼容存储的工程师。
>
> 读完能做什么：确认入口、数据落点、凭据边界和文档入口。

![对象存储域图](../../0-03-images/object-storage/00.jpg)

图 1-1：对象存储域图。

## 一、导航

| 目标 | 入口 |
| --- | --- |
| 了解设计边界 | 基本原理.md |
| 在 macOS 安装 | 安装教程-mac.md |
| 连接与对象操作 | 基本使用.md |

## 二、组件定位

MinIO 在本仓承担湖仓数据起点。它提供 S3 API 与 Web Console 两个入口。Doris、Flink 与 mc 通过 S3 API 读写对象。数据先落在对象存储。引擎再读取对象。

| 项 | 取值 |
| --- | --- |
| 角色 | 本机 S3 兼容对象存储 |
| 桶 | lakehouse |
| 前缀 | ods/user_profile/、ods/user_event/、paimon/ |
| 网络 | whd-net，别名 minio |
| 固定 IP | 172.30.0.3 |

## 三、版本基线

| 项 | 取值 |
| --- | --- |
| 镜像 | minio/minio:RELEASE.2025-02-07T23-21-09Z |
| 平台参数 | --platform linux/amd64 |
| 宿主平台 | macOS arm64，使用模拟运行 |
| mc 客户端 | 本机 brew 安装 |
| 镜像边界 | Docker Hub 的 minio/mc 于 2026-09-11 下架 |

## 四、端口目录

| 服务 | 容器内端口 | 宿主端口 | 用途 |
| --- | --- | --- | --- |
| S3 API | 9000 | 9000 | 程序读写对象 |
| Console | 9001 | 9001 | 浏览器管理 |

宿主机使用 http://localhost:9000。容器使用 http://minio:9000。浏览器管理台使用 http://localhost:9001。S3 配置不得写 9001。

| 路径 | 内容 |
| --- | --- |
| 1-02-object-storage/minio/data | 容器内 /data，对象数据 |
| s3://lakehouse/ods/user_profile/ | 画像数据 |
| s3://lakehouse/ods/user_event/ | 事件数据 |
| s3://lakehouse/paimon/ | Paimon warehouse |

## 五、凭据边界

| 项 | 口径 |
| --- | --- |
| 文件 | 1-02-object-storage/minio/.env |
| 权限 | 600 |
| 变量 | MINIO_AK、MINIO_SK、MINIO_TAG |
| 根凭据 | MINIO_AK 与 MINIO_SK 注入容器 |
| 口令长度 | 至少 8 位 |

真值只存本机 .env。该 .env 不入库，由 .env.example 复制填写。文档正文只写占位符。日志与截图不写真值。Console 支持另建 Access Key。多项目接入时使用专用密钥。

## 六、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | S3 API、端口分工、路径风格与边界 |
| 安装教程-mac.md | macOS 安装与验收 |
| 基本使用.md | 连接、对象操作、接入与备份 |

## 七、实测与边界

2026-11 在本机完成容器启动与验收。已验证健康接口返回 200。已验证 Console 登录。已验证同网络 DNS 解析。已验证 BE 视角端口探测。已验证 stop/start 后数据保留。

单机演示只建 lakehouse 桶。不启用 Versioning 与 Object Lock。Paimon 两条链路与 Flink Iceberg 的 JDBC 型已实测。其余表格式组合未验证。
