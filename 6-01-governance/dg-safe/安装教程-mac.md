# 安装教程

> **本文为草案**：命令按官方镜像约定整理，命令尚未实测。版本以官方发布页为准。

本文是 macOS 的安全组件学习环境安装流程。形态为 Ranger 与 Kerberos 两个容器。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Docker | Docker Desktop 已安装 |
| Ranger | 官方镜像，版本待确认 |
| Kerberos | 官方镜像，版本待确认 |
| 宿主端口 | 6080、8080、88 |
| 数据目录 | 6-01-governance/dg-safe/volumes |

## 二、安装前复核

① 确认 Docker 运行。

```bash
docker ps >/dev/null 2>&1 && echo ok
```

预期输出：ok。

② 查询端口占用。

```bash
lsof -nP -iTCP:6080 -iTCP:8080 -iTCP:88 -sTCP:LISTEN
```

预期输出：无行。

③ 检查数据目录。

```bash
ls -d 6-01-governance/dg-safe/volumes 2>/dev/null
```

预期输出：无行或空目录。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 6-01-governance/dg-safe/volumes/ranger 6-01-governance/dg-safe/volumes/kerberos
```

预期输出：无报错。

### 3.2 启动 Kerberos

```bash
docker run -d \
  --name kerberos \
  --network whd-net \
  -p 88:88 \
  -v "$(pwd)/6-01-governance/dg-safe/volumes/kerberos:/var/kerberos" \
  ranger/kerberos:待确认
```

预期输出：容器 ID。

### 3.3 启动 Ranger

```bash
docker run -d \
  --name ranger \
  --network whd-net \
  -p 6080:6080 -p 8080:8080 \
  -v "$(pwd)/6-01-governance/dg-safe/volumes/ranger:/data" \
  ranger/ranger:待确认
```

预期输出：容器 ID。

## 四、启动与验证

```bash
docker ps --filter name=kerberos --filter name=ranger --format '{{.Names}}\t{{.Status}}'
```

预期输出：两个容器状态为 Up。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 容器运行 | docker ps | 两个容器均 Up |
| 网络接入 | docker inspect | 包含 whd-net |
| 目录挂载 | docker inspect | 两个数据目录已挂载 |
| 端口映射 | docker ps | 三个端口已映射 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| Kerberos 启动失败 | 领域配置缺失 | 补齐领域与管理员配置 |
| Ranger 登录失败 | 初始化未完成 | 按官方流程初始化管理员 |
| 端口冲突 | 宿主端口占用 | 改用空闲端口 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
