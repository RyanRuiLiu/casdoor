# syntax=docker/dockerfile:1
# 基础镜像以 digest 固定，保留可读 tag；digest 保证内容不可变。由 Dependabot 创建 PR 更新，所需检查通过后合并
FROM casbin/casdoor:v4.38.0@sha256:7c7113de5b67a69cdb3cd2986219eb7fa603678ef52d0dc85818759395cf3720 AS base

# 构建期替换官方 index.html 中的品牌字段，不改上游业务代码
FROM python:3.15-alpine@sha256:13776e2caf0d34b5e76aedb7cec8682d4912b694e2cfda15ec7391124c1d211b AS index-patch
COPY scripts/patch-index.py /tmp/patch-index.py
COPY --from=base /web/build/index.html /tmp/index.html
RUN python3 /tmp/patch-index.py /tmp/index.html

FROM base
COPY --from=index-patch /tmp/index.html /web/build/index.html