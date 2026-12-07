# 对象存储

> 本文是四册文档的导航与基线页。
> 读者据此确认版本、端口、目录、凭据边界与验证状态。

## 一、导航

先读安装教程，再读基本使用。
基本原理说明设计取舍与边界。
四册文档互不替代。

## 二、基线

| 项 | 取值 |
| --- | --- |
| 版本 | 4.47 |
| 镜像 | chrislusf/seaweedfs:4.47 |
| 许可 | Apache 2.0 |
| 部署形态 | 单容器 mini，接入 whd-net |
| 固定 IP | 172.30.0.23 |
| 数据目录 | 1-02-object-storage/seaweedfs/data |
| 凭据目录 | 1-02-object-storage/seaweedfs/conf |
| 内存下限 | 16G |

一个 weed 二进制提供多类服务。
mini 模式把多类服务装进一个进程。

## 三、端口目录

| 服务 | 容器内端口 | 宿主端口 | 登录要求 |
| --- | --- | --- | --- |
| S3 网关 | 8333 | 18330 | AK 与 SK |
| master | 9333 | 18331 | 无登录 |
| volume | 9340 | 18333 | 状态接口 |
| filer | 8888 | 18335 | 无登录 |
| Admin UI | 23646 | 18336 | 表单登录 |
| WebDAV | 7333 | 不映射 | 本仓不使用 |
| Iceberg REST | 8181 | 不映射 | 容器内未验证 |

gRPC 端口不映射宿主。
容器间通信走 whd-net。
容器内 S3 地址为 http://seaweedfs:8333。
宿主 S3 地址为 http://localhost:18330。

## 四、凭据边界

AK 是访问密钥。
SK 是秘密密钥。
S3 凭据来自 1-02-object-storage/seaweedfs/.env。
S3 身份定义在 1-02-object-storage/seaweedfs/conf/s3.json。
文档正文只保留占位符。
.env 与 s3.json 权限均为 600。

anonymous 只读。
reader 只读。
writer 读写并带建桶权限。
admin 全权。
Admin UI 用表单登录。
master UI 与 filer UI 无登录。

## 五、文档清单

| 文档 | 回答什么 |
| --- | --- |
| README.md | 导航、基线、端口、凭据与边界 |
| 基本原理.md | 组件角色、数据路径与兼容边界 |
| 安装教程-mac.md | 怎么在 macOS 安装与验收 |
| 基本使用.md | 怎么连接、建桶、传对象与备份 |

## 六、实测与边界

2026-12-05 在 macOS Docker Desktop 完成 mini 单容器实测。
各服务健康接口、Admin UI 表单登录均验证通过。
reader 与 writer 权限边界、匿名只读边界均验证通过。
旧卷读取、服务名互访、stop/start 持久化均验证通过。

S3 网关实现的是 S3 子集。
Doris、Flink、Spark 的三种表格式接入均未验证。
Iceberg REST 8181 不映射宿主。
容器内 8181 是否启用未验证。
多节点 master、卷复制与 Erasure Coding 未纳入单容器形态。
