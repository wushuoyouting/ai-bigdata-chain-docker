# 安装教程

> **本文为草案**：命令按 faster-whisper 官方仓库约定整理，尚未实测，也未在本机执行。模型下载依赖网络。

本文是 macOS 的 faster-whisper 本地安装流程。形态为虚拟环境加模型缓存，不启动容器。

## 一、适用范围

| 项目 | 取值 |
| --- | --- |
| 操作系统 | macOS |
| Python | 3.9 及以上 |
| faster-whisper | 1.2.1 |
| 模型 | small |
| 设备与精度 | CPU，int8 |
| 部署形态 | 本地虚拟环境 |
| 缓存目录 | 7-02-ai/whisper/cache |

faster-whisper 通过 PyAV 解码音频，不要求系统安装 ffmpeg。

## 二、安装前复核

① 查询 Python 版本。

```bash
python3 --version
```

预期输出：Python 3.9 或更高版本。

② 检查虚拟环境目录。

```bash
ls -d 7-02-ai/whisper/.venv 2>/dev/null
```

预期输出：无行。

③ 检查缓存目录。

```bash
ls -d 7-02-ai/whisper/cache 2>/dev/null
```

预期输出：无行或空目录。

## 三、安装步骤

### 3.1 建目录

从项目根目录执行：

```bash
mkdir -p 7-02-ai/whisper/cache
```

预期输出：无报错。

### 3.2 建虚拟环境

```bash
python3 -m venv 7-02-ai/whisper/.venv
```

预期输出：无报错。

### 3.3 安装依赖

```bash
. 7-02-ai/whisper/.venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "faster-whisper==1.2.1"
```

预期输出：pip 最后打印 Successfully installed 行。

### 3.4 固化依赖清单

```bash
python -m pip freeze > 7-02-ai/whisper/requirements.txt
```

预期输出：requirements.txt 生成，含 faster-whisper 条目。

## 四、启动与验证

首次运行会下载 CTranslate2 格式模型。缓存指向仓库内的 ignore 目录。

```bash
. 7-02-ai/whisper/.venv/bin/activate
HF_HOME="$(pwd)/7-02-ai/whisper/cache" python - <<'PY'
from faster_whisper import WhisperModel

model = WhisperModel("small", device="cpu", compute_type="int8")
print("load ok")
PY
```

预期输出：load ok。

## 五、验收对照

| 判据 | 检查方式 | 通过标准 |
| --- | --- | --- |
| Python 版本 | python3 --version | 3.9 及以上 |
| 虚拟环境 | ls 7-02-ai/whisper/.venv | 目录存在 |
| 包导入 | from faster_whisper import WhisperModel | 无报错 |
| 模型加载 | WhisperModel small | 输出 load ok |
| 缓存位置 | 查看 7-02-ai/whisper/cache | 出现模型文件 |
| 忽略规则 | git check-ignore | cache 被忽略 |

## 六、故障速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 模型下载超时 | 网络无法访问 Hugging Face | 配置网络后重试 |
| 导入报 CTranslate2 错误 | 依赖版本冲突 | 重建虚拟环境后重装 |
| 内存占用高 | 模型过大或精度过高 | 使用 small 与 int8 |
| 音频解码失败 | 文件损坏或格式异常 | 更换 WAV 文件 |
| git 显示缓存文件 | 忽略规则未生效 | 检查 .gitignore 的 cache 项 |

本轮未执行上述命令。实测后再把预期输出改为本机输出。
