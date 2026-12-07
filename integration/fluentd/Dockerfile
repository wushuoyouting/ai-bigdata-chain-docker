# Fluentd S3 归档镜像：官方 debian 基础镜像加 fluent-plugin-s3 插件
# 1.19 起官方不再发 alpine 版，debian 版为多架构（amd64 与 arm64 原生）
FROM fluent/fluentd:v1.19.4-debian-2.1

RUN gem install fluent-plugin-s3 --no-document
