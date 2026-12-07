# 安装教程

> **本文为草案**：命令按官方包约定整理，命令尚未实测。版本以官方发布页为准。

本文是 macOS 的 OpenLineage 本地安装流程。形态为 Python 虚拟环境。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Python | 3.9 及以上 |
| 包 | openlineage-python |
| 版本 | 待确认 |
| 虚拟环境 | 6-01-governance/dg-meta/openlineage/.venv |

## 二、安装前复核

① 查询 Python 版本。

```bash
python3 --version
```

预期输出：Python 3.9 或更高版本。

② 检查虚拟环境目录。

```bash
ls -d 6-01-governance/dg-meta/openlineage/.venv 2>/dev/null
```

预期输出：无行。

## 三、安装步骤

### 3.1 建虚拟环境

从项目根目录执行：

```bash
python3 -m venv 6-01-governance/dg-meta/openlineage/.venv
```

预期输出：无报错。

### 3.2 安装依赖

```bash
. 6-01-governance/dg-meta/openlineage/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install openlineage-python
```

预期输出：pip 打印安装完成行。

### 3.3 固化依赖

```bash
python -m pip freeze > 6-01-governance/dg-meta/openlineage/requirements.txt
```

预期输出：requirements.txt 生成。

## 四、启动与验证

```bash
. 6-01-governance/dg-meta/openlineage/.venv/bin/activate
python -c "import openlineage_python; print('import ok')"
```

预期输出：import ok。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| Python 版本 | python3 --version | 3.9 及以上 |
| 虚拟环境 | ls 6-01-governance/dg-meta/openlineage/.venv | 目录存在 |
| 包导入 | python -c import | 输出 import ok |
| 依赖固化 | 查看 requirements.txt | 文件存在 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 安装失败 | 包名或版本不匹配 | 核对官方发布页 |
| 导入失败 | 虚拟环境未激活 | 重新激活后重试 |
| 依赖冲突 | 包版本不兼容 | 重建虚拟环境 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。

