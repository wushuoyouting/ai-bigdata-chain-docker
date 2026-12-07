# Apache Flume 单容器镜像
# 基础镜像 eclipse-temurin:8-jre 为 arm64 原生多架构镜像
# Flume 1.11.0 仅支持 Java 8，Kafka 客户端为 3.x，与 broker 4.x 兼容
FROM eclipse-temurin:8-jre

ARG FLUME_VERSION=1.11.0

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fSL "https://archive.apache.org/dist/flume/${FLUME_VERSION}/apache-flume-${FLUME_VERSION}-bin.tar.gz" \
       -o /tmp/apache-flume.tar.gz \
    && tar -xzf /tmp/apache-flume.tar.gz -C /opt \
    && mv "/opt/apache-flume-${FLUME_VERSION}-bin" /opt/flume \
    && rm /tmp/apache-flume.tar.gz

ENV FLUME_HOME=/opt/flume
ENV PATH=/opt/flume/bin:$PATH

WORKDIR /opt/flume
