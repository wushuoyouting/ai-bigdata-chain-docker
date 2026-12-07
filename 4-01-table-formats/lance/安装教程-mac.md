# 安装教程

> **本文为草案**：命令按 Lance 官方首页与仓库约定整理，尚未实测，也未在本机执行。Docker 守护进程恢复后也不涉及本组件，需本机 Python 环境实测。

本文是 macOS 的 pylance 安装流程。形态为本地 Python 虚拟环境，不启动容器。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Python | 3.9 及以上 |
| pylance | 15.0.0 |
| 形态 | 本地虚拟环境 |
| 数据目录 | 4-01-table-formats/lance/data |
| 依赖 | pyarrow、pandas、duckdb |

版本来自 Lance 仓库发布记录。PyPI 包名以安装时解析结果为准。

## 二、安装前复核

① 查询 Python 版本。

```bash
python3 --version
```

预期输出：Python 3.9 或更高版本。

② 检查虚拟环境目录。

```bash
ls -d 4-01-table-formats/lance/.venv 2>/dev/null
```

预期输出：无行。已有目录时先确认是否为同一版本环境。

③ 检查数据目录。

```bash
ls -d 4-01-table-formats/lance/data 2>/dev/null
```

预期输出：无行或空目录。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 4-01-table-formats/lance/data
```

预期输出：无报错。

### 3.2 建虚拟环境

```bash
python3 -m venv 4-01-table-formats/lance/.venv
```

预期输出：无报错。目录下出现 bin、lib 与 pyvenv.cfg。

### 3.3 安装依赖

```bash
. 4-01-table-formats/lance/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "pylance==15.0.0" pyarrow pandas duckdb
```

预期输出：pip 最后打印 Successfully installed 行。

### 3.4 固化依赖清单

```bash
python -m pip freeze > 4-01-table-formats/lance/requirements.txt
```

预期输出：requirements.txt 生成，含 pylance 与 pyarrow。

## 四、启动与验证

Lance 没有服务进程。验证方式是导入包并创建对象。

```bash
. 4-01-table-formats/lance/.venv/bin/activate
python -c "import lance, pyarrow, duckdb; print('import ok')"
```

预期输出：import ok。

再验证写目录权限。

```bash
python - <<'PY'
import lance
import pyarrow as pa

tbl = pa.table({"id": [1, 2], "name": ["a", "b"]})
lance.write_dataset(tbl, "4-01-table-formats/lance/data/smoke.lance")
print("write ok")
PY
```

预期输出：write ok。目录下出现 smoke.lance 数据集。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| Python 版本 | python3 --version | 3.9 及以上 |
| 虚拟环境 | ls 4-01-table-formats/lance/.venv | 目录存在 |
| 包导入 | python -c import lance | 输出 import ok |
| 数据集写入 | 写 smoke.lance | 输出 write ok |
| 依赖固化 | 查看 requirements.txt | 含 pylance 与 pyarrow |
| 数据忽略 | git check-ignore | data 与 .venv 被忽略 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| pip 找不到 pylance 15.0.0 | PyPI 版本未同步 | 核对官方发布页后调整版本号 |
| 导入 lance 报架构错误 | wheel 与系统架构不匹配 | 重建虚拟环境后重装 |
| 写入报权限错误 | data 目录不可写 | 检查目录属主与路径 |
| duckdb 查询崩溃 | duckdb 版本过低 | 升级到官方要求的版本 |
| git 显示数据目录 | 忽略规则未生效 | 检查 .gitignore 新增项 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
