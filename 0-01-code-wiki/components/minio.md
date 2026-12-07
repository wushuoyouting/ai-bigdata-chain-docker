# MinIO

## 1. 定位

MinIO 是 S3 兼容对象存储。
本仓用 MinIO 作为湖仓数据起点。
它也承载 Paimon warehouse。
Doris、Flink 与 mc 都通过 S3 API 访问它。

## 2. 文档结构

1-02-object-storage/minio/ 使用统一四册。

| 文档 | 一级标题 | 职责 |
| --- | --- | --- |
| README.md | MinIO 对象存储 | 定位、基线、端口、目录与文档入口 |
| 基本原理.md | 基本原理 | S3 API、Console 与引擎访问路径 |
| 安装教程-mac.md | 安装教程 | macOS 安装、参数检查与验收 |
| 基本使用.md | 基本使用 | 入口、脚本、Web、组件接入与对象操作 |

基本使用按七章组织。

| 章 | 内容 |
| --- | --- |
| 一 | 入口与凭据 |
| 二 | 脚本连接 |
| 三 | Web 端连接 |
| 四 | 组件接入 |
| 五 | 对象操作 |
| 六 | 迁移备份 |
| 七 | 操作验收 |

截图目录为 0-03-images/object-storage/minio/。

## 3. 部署形态

| 项 | 值 |
| --- | --- |
| 目录 | 1-02-object-storage/minio/ |
| 服务名 | minio |
| 固定 IP | 172.30.0.3 |
| 容器 S3 endpoint | http://minio:9000 |
| 宿主 S3 endpoint | http://localhost:9000 |
| Console | http://localhost:9001 |
| 部署 | 单条 docker run，不用 Compose |
| 镜像 tag | 固定在 1-02-object-storage/minio/.env |
| 平台 | linux/amd64 |
| 数据卷 | 1-02-object-storage/minio/data:/data |

9000 是 S3 API。
9001 是 Console。
9001 不能作为 S3 endpoint。

## 4. 启动

命令从仓库根目录执行。

```bash
mkdir -p $(pwd)/1-02-object-storage/minio/data
set -a; . $(pwd)/1-02-object-storage/minio/.env; set +a

docker run -d \
  --name minio \
  --network whd-net \
  --network-alias minio \
  --ip 172.30.0.3 \
  --platform linux/amd64 \
  -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER="$MINIO_AK" \
  -e MINIO_ROOT_PASSWORD="$MINIO_SK" \
  -v $(pwd)/1-02-object-storage/minio/data:/data \
  "minio/minio:$MINIO_TAG" \
  server /data --console-address ":9001"
```

| 参数 | 说明 |
| --- | --- |
| --network-alias minio | 容器内统一写 http://minio:9000 |
| -p 9000 | S3 API |
| -p 9001 | Console，仅浏览器使用 |
| --console-address ":9001" | 固定 Console 端口 |
| MINIO_ROOT_USER | 根账号，真值在 .env |
| MINIO_ROOT_PASSWORD | 根口令，真值在 .env |
| -v .../data:/data | 对象数据持久化 |

## 5. 安装边界

安装阶段不建桶。
安装阶段不建前缀。
安装阶段不上传文件。
安装阶段不建 access key。
交付时 data/ 应仅有 .minio.sys。

项目阶段常用约定如下。

| 约定 | 值 |
| --- | --- |
| 桶 | lakehouse |
| 前缀 | ods/user_profile/、ods/user_event/、paimon/ |
| S3 Load endpoint | http://minio:9000 |
| Paimon warehouse | s3://lakehouse/paimon |

## 6. 验证

```bash
curl -fsS http://localhost:9000/minio/health/live \
  -o /dev/null -w '%{http_code}\n'

curl -fsS -o /dev/null -w '%{http_code}\n' \
  http://localhost:9001

docker run --rm --network whd-net busybox:1.36 \
  sh -c 'getent hosts minio && nc -zv minio 9000'

docker exec doris-be sh -c \
  'getent hosts minio && wget -qO- http://minio:9000/minio/health/live && echo OK'
```

期望结果如下。

| 检查 | 通过判据 |
| --- | --- |
| S3 API | 返回 200 |
| Console | 返回 200 |
| 同网络解析 | 解析到 172.30.0.3，端口 9000 可达 |
| BE 侧访问 | 解析成功，健康接口返回内容 |

## 7. 使用方式

| 方式 | 适用 |
| --- | --- |
| Console 9001 | 浏览器管理 |
| 宿主 mc | 日常运维与脚本 |
| 同网络 mc 容器 | 验证跨容器 DNS |
| AWS CLI / boto3 | 通用 S3 客户端 |
| 预签名 URL | 临时下载或上传 |
| Doris / Flink | Load 入仓与 Paimon 写湖 |

三条口径如下。

1. 9000 是 S3 API。
2. 容器内 endpoint 写 http://minio:9000。
3. path-style 属性按场景选择。

## 8. S3 参数口径

| 场景 | 凭据属性 | path-style 属性 | 本次状态 |
| --- | --- | --- | --- |
| Doris S3 Load | s3.access_key / s3.secret_key | use_path_style = "true" | 未验证 |
| Doris Paimon Catalog | s3.access_key / s3.secret_key | s3.path-style-access = "true" | 未验证 |
| Flink Paimon | s3.access-key / s3.secret-key | s3.path.style.access = 'true' | 未验证 |
| Iceberg | 按 catalog 配置 | s3.path-style-access = "true" | 未验证 |

属性名不要互换。
Doris Paimon Catalog 写 s3.path.style.access 会触发文件实现查找错误。
手动验证命令本次未执行。

## 9. 与其他组件的关系

| 调用方 | 地址 | 用途 | 本次状态 |
| --- | --- | --- | --- |
| Doris BE | http://minio:9000 | S3 Load 下载 | 未验证 |
| Doris FE | http://minio:9000 | Paimon Catalog 元数据 | 未验证 |
| Flink | http://minio:9000 | Paimon warehouse 读写 | 未验证 |
| Iceberg | http://minio:9000 | 表文件读写 | 未验证 |
| Milvus | http://minio:9000 | 向量数据本体 | 已接入 |
| mc 与本机客户端 | http://localhost:9000 | 对象管理 | 已接入 |

## 10. 排障要点

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| S3 Load Connection refused | BE 未接入网络或 endpoint 写 localhost | 改 http://minio:9000 |
| 本机 curl 通、导入失败 | 下载方是 BE | 做 BE 侧验证 |
| 9001 写进 s3.endpoint | Console 口不是 API | 改 9000 |
| AccessDenied | AK/SK 错或时间差大 | 核对凭据与时间 |
| 签名不匹配且密钥正确 | 走了 virtual-host 风格 | 开启对应 path-style |
| bucket does not exist | 桶名或前缀写错 | 用 mc ls 核对 |
| 容器起不来 | 根口令少于 8 位 | 换 8 位以上口令 |
| 删容器后数据还在 | 数据卷未删 | 只有显式清目录才清数据 |
