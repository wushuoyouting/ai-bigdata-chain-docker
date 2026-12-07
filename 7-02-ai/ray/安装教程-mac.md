# 安装教程

> **本文为草案**：命令按 Ray 官方发布版本与仓库约定整理，尚未实测，也未在本机执行。Docker 守护进程不参与本组件安装。

本文是 macOS 的 Ray 单机 Head 安装流程。形态为本地 Python 虚拟环境。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Python | 3.9 及以上 |
| Ray | 2.60.1 |
| 安装包 | ray[data] |
| 形态 | 本地虚拟环境，单机 Head |
| Dashboard | 不启用 |
| 虚拟环境 | 7-02-ai/ray/.venv |

版本来自 Ray 仓库发布记录。

## 二、安装前复核

① 查询 Python 版本。

```bash
python3 --version
```

预期输出：Python 3.9 或更高版本。

② 检查虚拟环境目录。

```bash
ls -d 7-02-ai/ray/.venv 2>/dev/null
```

预期输出：无行。

③ 查询内存。

```bash
vm_stat | head -3
```

预期输出：命令正常返回。本机内存下限按项目根目录 README 的 16G 执行。

## 三、安装步骤

### 3.1 建虚拟环境

从项目根目录执行：

```bash
python3 -m venv 7-02-ai/ray/.venv
```

预期输出：无报错。

### 3.2 安装 Ray

```bash
. 7-02-ai/ray/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "ray[data]==2.60.1"
```

预期输出：pip 最后打印 Successfully installed 行。

### 3.3 固化依赖清单

```bash
python -m pip freeze > 7-02-ai/ray/requirements.txt
```

预期输出：requirements.txt 生成，含 ray 条目。

## 四、启动与验证

Ray 由 Python 进程按需启动，无常驻服务。

```bash
. 7-02-ai/ray/.venv/bin/activate
python - <<'PY'
import ray

ray.init(num_cpus=2, include_dashboard=False)

@ray.remote
def add(a, b):
    return a + b

print(ray.get(add.remote(1, 2)))
ray.shutdown()
PY
```

预期输出：3。

再验证 Ray Data 导入。

```bash
python -c "import ray.data; print('data ok')"
```

预期输出：data ok。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| Python 版本 | python3 --version | 3.9 及以上 |
| 虚拟环境 | ls 7-02-ai/ray/.venv | 目录存在 |
| Ray 版本 | python -c import ray | ray 可导入 |
| Task 执行 | 运行 add 示例 | 输出 3 |
| Ray Data | import ray.data | 输出 data ok |
| 依赖固化 | 查看 requirements.txt | 含 ray 条目 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| pip 找不到 2.60.1 | Python 版本不兼容 | 换个 Python 版本重建环境 |
| ray.init 卡住 | 端口或临时目录冲突 | 关闭旧 Ray 进程后重试 |
| Dashboard 端口被占用 | 默认端口冲突 | 本教程不启用 Dashboard |
| 内存不足 | 任务并发过高 | 降低 num_cpus 后重试 |
| git 显示虚拟环境 | 忽略规则未生效 | 检查 .gitignore 的 7-02-ai/ray/.venv 项 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
