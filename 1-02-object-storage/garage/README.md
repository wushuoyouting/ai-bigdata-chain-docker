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
| 版本 | v2.6.0，2026-11-25 发布 |
| 镜像 | dxflrs/garage:v2.6.0 |
| 许可 | AGPLv3 |
| 部署形态 | 单容器 single-node，接入 whd-net |
| 固定 IP | 172.30.0.24 |
| 数据目录 | 1-02-object-storage/garage/data |
| 配置目录 | 1-02-object-storage/garage/conf |
| 内存下限 | 16G |

镜像基于 scratch 构建。
容器内没有 shell。
命令行操作通过 docker exec garage /garage 调用。

## 三、端口目录

| 服务 | 容器内端口 | 宿主端口 | 说明 |
| --- | --- | --- | --- |
| S3 API | 3900 | 19390 | 对象请求入口 |
| 节点间 RPC | 3901 | 不映射 | 单节点自通 |
| 静态网站 | 3902 | 不启用 | 本仓不使用 |
| Admin API 与 Web 界面 | 3903 | 19393 | 集群管理面板 |

宿主端口避开 MinIO、RustFS 与 SeaweedFS 的端口段。
容器内访问地址为 http://garage:3900。
region 固定为 garage。

## 四、凭据边界

AK 是访问密钥。
SK 是秘密密钥。
两个值来自 1-02-object-storage/garage/.env。
Admin token 来自同一文件。
文档正文只保留占位符。
.env 权限为 600。

S3 密钥默认不关联任何桶。
授权走 key 与 bucket allow。
授权动作包括 read、write 与 owner。
管理令牌走明文 HTTP。
远程管理前必须加 HTTPS 或 VPN。

## 五、文档清单

| 文档 | 回答什么 |
| --- | --- |
| README.md | 导航、基线、端口、凭据与边界 |
| 基本原理.md | 组件角色、数据路径与兼容边界 |
| 安装教程-mac.md | 怎么在 macOS 安装与验收 |
| 基本使用.md | 怎么连接、建桶、传对象与迁移 |

## 六、实测与边界

2026-12-05 在 macOS Docker Desktop 完成部署实测。
健康接口、节点状态、默认桶与密钥自动创建均验证通过。
mc 建桶、对象读写、匿名访问拒绝均验证通过。
服务名互访、mc 镜像复制、stop/start 持久化均验证通过。

v2 已删除旧参数 replication_mode。
副本数写 replication_factor。
Garage 无 versioning。
Garage 无 Object Lock。
Doris、Flink、Spark 的 Paimon、Iceberg、Hudi 接入均未验证。
多节点部署与跨机房复制未纳入单容器形态。
