# syntax=docker/dockerfile:1
# 基镜像按 digest 钉版（tag 供人读，digest 承诺内容不可变）；升版 = 换 digest，走正常评审
FROM casbin/casdoor:v4.37.0@sha256:b4b23adefe0e32cc15367a9ff4a0eb4d7eb5871659ba1bf4770d840a702edaea AS base

# 构建期替换官方 index.html 中的品牌字段，不改上游业务代码
FROM python:3.12-alpine@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc AS index-patch
COPY scripts/patch-index.py /tmp/patch-index.py
COPY --from=base /web/build/index.html /tmp/index.html
RUN python3 /tmp/patch-index.py /tmp/index.html

FROM base
COPY --from=index-patch /tmp/index.html /web/build/index.html