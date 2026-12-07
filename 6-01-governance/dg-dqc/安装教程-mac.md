# 安装教程

> **本文为草案**：命令按官方包约定整理，命令尚未实测。版本以官方发布页为准。

本文是 macOS 的数据质量工具安装流程。形态为一个共享 Python 虚拟环境。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Python | 3.9 及以上 |
| 工具 | Great Expectations、Soda、dbt tests |
| 形态 | 本地虚拟环境 |
| 数据目录 | 6-01-governance/dg-dqc/data |

## 二、安装前复核

① 查询 Python 版本。

```bash
python3 --version
```

预期输出：Python 3.9 或更高版本。

② 检查虚拟环境目录。

```bash
ls -d 6-01-governance/dg-dqc/.venv 2>/dev/null
```

预期输出：无行。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 6-01-governance/dg-dqc/data
```

预期输出：无报错。

### 3.2 建虚拟环境

```bash
python3 -m venv 6-01-governance/dg-dqc/.venv
```

预期输出：无报错。

### 3.3 安装依赖

```bash
. 6-01-governance/dg-dqc/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install great_expectations soda-core dbt-core dbt-duckdb
```

预期输出：pip 打印安装完成行。

### 3.4 固化依赖

```bash
python -m pip freeze > 6-01-governance/dg-dqc/requirements.txt
```

预期输出：requirements.txt 生成。

## 四、启动与验证

```bash
. 6-01-governance/dg-dqc/.venv/bin/activate
great_expectations --version
soda --version
dbt --version
```

预期输出：三个命令均打印版本号。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| Python 版本 | python3 --version | 3.9 及以上 |
| 虚拟环境 | ls .venv | 目录存在 |
| Great Expectations | great_expectations --version | 输出版本号 |
| Soda | soda --version | 输出版本号 |
| dbt | dbt --version | 输出版本号 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 命令不存在 | 虚拟环境未激活 | 重新激活 |
| 依赖冲突 | 包版本不兼容 | 重建虚拟环境 |
| 规则运行失败 | 数据源连接错误 | 核对连接参数 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
