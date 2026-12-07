# 安装教程

本文是 macOS 上宿主 PostgreSQL 启用 pgvector 扩展的流程。无容器，全程使用宿主进程。扩展已随 Homebrew 装好，教程只做确认与启用。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| PostgreSQL | 14.20，Homebrew 安装，宿主进程 |
| pgvector | 0.8.6，全局可用 |
| 形态 | 无容器，库级启用 |
| 学习库 | vector_test，新建 |

## 二、安装前复核

① 确认 PostgreSQL 运行中。

```bash
brew services list | grep postgresql
```

预期输出：postgresql@14 行内 Status 列为 started。未启动时执行 brew services start postgresql@14。

② 确认连接与版本。

```bash
psql --version
```

预期输出：psql (PostgreSQL) 14.20。

③ 确认扩展可用。

```bash
psql -d postgres -tAc "SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name='vector';"
```

预期输出：vector|0.8.6|0.8.6。第三列为空表示扩展包未装，走第六章故障速查。

## 三、安装步骤

### 3.1 建学习库

```bash
createdb -e vector_test
```

预期输出：打印 CREATE DATABASE vector_test。库已存在时报 already exists，换库名或直接复用。

### 3.2 启用扩展

```bash
psql -d vector_test -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

预期输出：CREATE EXTENSION。

## 四、启动与验证

无容器无新进程，验证分三步：

```bash
psql -d vector_test -tAc "SELECT extname, extversion FROM pg_extension WHERE extname='vector';"
```

预期输出：vector | 0.8.6。

```bash
psql -d vector_test -c "CREATE TABLE doc_vec (id int PRIMARY KEY, embedding vector(4));"
```

预期输出：CREATE TABLE。

```bash
psql -d vector_test -c "INSERT INTO doc_vec VALUES (1, ARRAY[0.1,0.2,0.3,0.4]);"
```

预期输出：INSERT 0 1。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| 扩展启用 | psql 查 pg_extension 的 extname 与 extversion | 输出 vector 与 0.8.6 |
| 类型可用 | 建 doc_vec 表带 vector(4) 列 | 返回 CREATE TABLE |
| 写入可用 | 插入一行向量 | 返回 INSERT 0 1 |
| 检索可用 | 基本使用.md 的余弦查询 | 返回按距离排序的两行 |
| 库隔离 | psql -lqt 列库 | datapivot 等既有库无 vector 扩展记录 |

## 六、故障速查

| 现象 | 原因与处理 |
| --- | --- |
| 查扩展报 extension vector is not available | 扩展包未装，执行 brew install pgvector，然后 brew services restart postgresql@14 |
| psql 连接报 Could not connect | PostgreSQL 未运行，执行 brew services start postgresql@14 |
| CREATE EXTENSION 报 duplicate | 扩展已在库内启用，无需处理，继续验证步骤 |
| 插入报 dimension 不符 | 写入向量维度与列声明维度不一致，统一两者维度 |
| createdb 报 already exists | 库已建过，直接复用或换新库名 |
