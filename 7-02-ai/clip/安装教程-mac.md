# 安装教程

> **本文为草案**：命令按 open_clip_torch 包约定整理，尚未实测，也未在本机执行。模型下载依赖网络。

本文是 macOS 的 CLIP 本地安装流程。形态为虚拟环境加模型缓存，不启动容器。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Python | 3.9 及以上 |
| open-clip-torch | 4.2.2 |
| 模型 | openai/clip-vit-base-patch32 |
| 部署形态 | 本地虚拟环境 |
| 缓存目录 | 7-02-ai/clip/cache |

## 二、安装前复核

① 查询 Python 版本。

```bash
python3 --version
```

预期输出：Python 3.9 或更高版本。

② 检查虚拟环境目录。

```bash
ls -d 7-02-ai/clip/.venv 2>/dev/null
```

预期输出：无行。

③ 检查缓存目录。

```bash
ls -d 7-02-ai/clip/cache 2>/dev/null
```

预期输出：无行或空目录。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 7-02-ai/clip/cache
```

预期输出：无报错。

### 3.2 建虚拟环境

```bash
python3 -m venv 7-02-ai/clip/.venv
```

预期输出：无报错。

### 3.3 安装依赖

```bash
. 7-02-ai/clip/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "open-clip-torch==4.2.2" pillow
```

预期输出：pip 最后打印 Successfully installed 行。

### 3.4 固化依赖清单

```bash
python -m pip freeze > 7-02-ai/clip/requirements.txt
```

预期输出：requirements.txt 生成，含 open-clip-torch 条目。

## 四、启动与验证

首次运行会下载模型权重。缓存指向仓库内的 ignore 目录。

```bash
. 7-02-ai/clip/.venv/bin/activate
HF_HOME="$(pwd)/7-02-ai/clip/cache" python - <<'PY'
import open_clip

model, _, preprocess = open_clip.create_model_and_transforms(
    "clip-vit-base-patch32",
    pretrained="openai",
)
print(type(model).__name__)
PY
```

预期输出：CLIP 类名。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| Python 版本 | python3 --version | 3.9 及以上 |
| 虚拟环境 | ls 7-02-ai/clip/.venv | 目录存在 |
| 包导入 | import open_clip | 无报错 |
| 模型加载 | create_model_and_transforms | 输出 CLIP 类名 |
| 缓存位置 | 查看 7-02-ai/clip/cache | 出现模型文件 |
| 忽略规则 | git check-ignore | cache 被忽略 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 模型下载超时 | 网络无法访问权重地址 | 配置网络后重试 |
| 导入报 torch 错误 | 依赖版本冲突 | 重建虚拟环境后重装 |
| 模型名错误 | pretrained 参数写错 | 核对 openai 与模型名 |
| 图片预处理报错 | Pillow 未安装或图片损坏 | 重装 Pillow 或更换图片 |
| git 显示缓存文件 | 忽略规则未生效 | 检查 .gitignore 的 cache 项 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
