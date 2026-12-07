# Whisper 本地实践文档

> 官方中文教程：暂无。官方文档：https://github.com/SYSTRAN/faster-whisper

# Whisper 音频转写模型

> **一句话结论**：Whisper 把音频转成文字。本仓用 faster-whisper 在 macOS CPU 上执行转写，不启动服务进程。本文为草案，命令尚未实测。

> **本文解决什么**：说明 Whisper 的定位、版本基线与目录约定。
>
> **适用谁**：想在本机验证音频转写与文本嵌入串联的工程师。
>
> **读完能做什么**：把音频转成带时间戳的文本，再交给 BGE-M3 生成向量。

---

## 一、组件定位

faster-whisper 是 Whisper 的 CTranslate2 实现。它用更少内存完成转写。

本仓基线模型为 small，计算类型为 int8。形态为本地虚拟环境。

| 项 | 取值 |
| --- | --- |
| Python 包 | faster-whisper |
| 包版本 | 1.2.1 |
| 模型 | small |
| 计算类型 | int8 |
| 设备 | CPU |
| 部署形态 | 本地虚拟环境 |
| 缓存目录 | 7-02-ai/whisper/cache |

faster-whisper 用 PyAV 解码音频，不依赖系统 ffmpeg 安装。

## 二、与既有组件的关系

| 组件 | 分工 |
| --- | --- |
| Whisper | 音频转文字 |
| BGE-M3 | 文本转向量 |
| Lance | 存音频、文本与向量 |
| Milvus | 在线向量检索 |

## 三、文档清单

| 文档 | 回答什么 |
| --- | --- |
| 基本原理.md | CTranslate2 与 CPU int8 取舍 |
| 安装教程-mac.md | 怎么在 macOS 安装 faster-whisper |
| 基本使用.md | 怎么做音频转写与结果输出 |

## 四、边界

small 模型适合本机学习。长音频与高精度场景需更大模型。

模型权重与转写结果放入 cache 目录，不入库。

本轮命令尚未实测。
