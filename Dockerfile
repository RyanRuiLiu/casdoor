# syntax=docker/dockerfile:1
# 基镜像按 digest 钉版（tag 供人读，digest 承诺内容不可变）；升版 = 换 digest，走正常评审
FROM casbin/casdoor:v4.37.0@sha256:b4b23adefe0e32cc15367a9ff4a0eb4d7eb5871659ba1bf4770d840a702edaea