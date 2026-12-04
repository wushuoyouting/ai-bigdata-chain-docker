# 智能计算

> **一句话定位**：本目录覆盖 AI 计算、模型训练、模型注册与嵌入模型。Ray 负责调度，模型负责推理，向量库负责检索。

> **本文解决什么**：说明 AI 域的文章对应章节、组件分工与本仓落点。
>
> **适用谁**：想在本机练习机器学习与多模态嵌入的工程师。
>
> **读完能做什么**：区分训练、嵌入、调度与检索，按目录进入练习。

![AI 与机器学习](../images/ai-machine-learning.jpg)

---

## 一、文章对应章节

文章把 Spark MLlib、Ray、PyTorch、TensorFlow、MLflow 与 Kubeflow 列入 AI 与机器学习。

| 能力 | 组件 |
| --- | --- |
| 分布式 Python 计算 | Ray |
| 深度学习训练 | PyTorch、TensorFlow |
| Spark 机器学习 | Spark MLlib |
| 实验跟踪与模型注册 | MLflow |
| Kubernetes 流水线 | Kubeflow |
| 文本、图文与音频嵌入 | BGE-M3、CLIP、Whisper |
| 文档智能 | MinerU |

## 二、目录清单

| 目录 | 内容 |
| --- | --- |
| ray | Task、Actor 与 Ray Data |
| pytorch | 张量与模型训练 |
| tensorflow | Keras 建模与训练 |
| spark-mllib | Spark DataFrame 上的机器学习 |
| mlflow | 实验、指标与模型版本 |
| kubeflow | Kubernetes 上的流水线 SDK |
| bge-m3 | 文本向量生成 |
| clip | 图片与文本向量生成 |
| whisper | 音频转写 |
| mineru | 文档解析 |

## 三、边界

模型生成向量。Milvus 与 pgvector 负责向量检索。Ray 负责并发调度。三者职责不同。

Kubeflow 需要 Kubernetes 集群。本仓只写 SDK 学习草案。

新增组件的文档为草案，命令尚未实测。

## 四、本篇小结

① AI 域覆盖训练、调度、模型注册与嵌入。

② 模型不替代向量库。

③ Ray 不替代模型推理本身。

④ 新增组件为草案。
