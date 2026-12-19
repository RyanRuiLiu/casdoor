# casdoor

[![docker](https://github.com/RyanRuiLiu/casdoor/actions/workflows/docker.yml/badge.svg)](https://github.com/RyanRuiLiu/casdoor/actions/workflows/docker.yml)

`ryanliu.cn` 的账号中心（Casdoor），独立 Compose 项目，对外域名 `auth.ryanliu.cn`。

## 仓库结构

| 路径 | 用途 |
| --- | --- |
| `Dockerfile` | 派生镜像：基础镜像以 digest 固定，构建期执行 `scripts/patch-index.py` 替换 `index.html` 中的官方品牌字段 |
| `scripts/patch-index.py` | 构建期品牌补丁：替换官方 `index.html` 的标题、图标、描述、manifest 与加载提示文案 |
| `compose.yaml` | 平台标准编排：非 root、只读根文件系统、`cap_drop: ALL`、仅接入 `web` 网络、不发布端口 |
| `.env.example` | 运行时配置模板（复制为 `.env`） |
| `.github/workflows/docker.yml` | 复用共享构建工作流；`main` 上构建成功后调 `deploy-casdoor` 钩子 |
| `.github/workflows/dependabot-auto-merge.yml`、`.github/dependabot.yml` | 依赖每周更新与 patch/minor 自动合并 |

## 配置

全部经环境变量注入（键清单见 [.env.example](.env.example)）：

| 键 | 说明 |
| --- | --- |
| `driverName` / `dataSourceName` / `dbName` | SQLite，库文件落盘在容器 `/data/casdoor.db`（宿主 `./data`） |
| `httpport` | 容器内监听端口 `8000`，Caddy 反代与健康检查都指向 `casdoor:8000` |
| `runmode` | `prod` |
| `origin` | 对外基址 `https://auth.ryanliu.cn` |
| `defaultApplication` | 无应用参数的登录入口使用 `app-ryanliu`（组织 `ryanliu` 用户）；管理后台从 `/login/built-in` 登录 |
| `forceLanguage` / `defaultLanguage` | 界面语言固定为中文 `zh` |
| `initAdminPassword` | 仅首次建库时设置内置管理员 `built-in/admin` 的初始密码；登录后立即修改 |
| `logConfig` | `{"adapter":"console"}`，日志走容器 stdout |

`.env` 是本地编辑副本；服务器运行时配置由 infra 的 `secrets/casdoor.env.enc` 解密生成，变更通过 infra 的 `set-project-env.ps1` 提交并部署。服务器上的 `compose.env` 仅用于 Compose 变量插值，不承载应用配置。

健康检查端点：`GET /api/health`。

## 业务授权边界

Casdoor 仅承担身份认证与 OIDC/OAuth 令牌签发。业务项目的成员、角色、权限与设备范围不由本实例判定；`ntu-shower` 按 ADR-0031 将项目授权事实保存在项目 SQLite，由 OPA 作出授权决定。Casdoor 中的 OAuth Scopes 白名单保持 `openid`、`profile`，不授予业务动作 scope；历史上的项目 Role、Permission 与业务 Group 不再被应用读取，清理按对应项目迁移记录执行。

### Docker 运行

```bash
cp .env.example .env                        # 填入实际值；该文件不入库
# Linux 本地：容器内 uid 33 需写入数据目录；Docker Desktop 可跳过
mkdir -p data && sudo chown 33:33 data
IMAGE=casdoor TAG=local docker compose up -d --build
```

`IMAGE`/`TAG` 仅用于本地镜像插值；服务器由 `compose.env` 提供。

## 数据与备份

仓库根 `data/` 保存 `casdoor.db`（属主 `33:33`）。infra 每日对 SQLite 在线生成一致性副本并随项目快照备份到 Cloudflare R2；不要直接拷贝 `data/` 作为备份。容器根文件系统只读，不支持本地文件存储；头像或 Logo 上传需配置云存储提供者。

## 部署

推送 `main` 后自动执行：CI 构建镜像 → 推送 ACR（单一 `main` 标签）→ 以提交 SHA 与镜像 digest 签名的 webhook 触发服务器 `deploy casdoor release` → 服务器校验 SOPS 环境、检出该 SHA 的配置、按 `main@digest` 拉取镜像、健康检查并写入发布记录。回滚在服务器执行 `deploy casdoor rollback`。

| 项 | 值 |
| --- | --- |
| 应用目录 | `/opt/casdoor` |
| 数据目录 | `/opt/casdoor/data`（`33:33`，`0750`） |
| 反向代理 | Caddy 站点 `auth.ryanliu.cn` → `casdoor:8000` |
| 备份登记 | `casdoor` / `database`（sqlite，`/opt/casdoor/data/casdoor.db`） |
| 部署钩子 | `deploy-casdoor` |

## 升级

1. Dependabot 的 `docker` 生态每周检查 `Dockerfile` 中 `FROM` 的 tag 与 digest，并创建更新 PR；
   tag 不变的 digest-only 刷新同样创建 PR，并在检查通过后自动合并。
2. PR 需通过 `docker / build` 等 required checks；若上游 `index.html` 结构变化导致品牌补丁校验失败，需同步调整 `scripts/patch-index.py`；major 与预发布版本由人工审阅。
3. 合并至 `main` 后自动构建与部署；也可根据上游 Release 手动更新 `FROM` 的 tag 与 digest 并创建 PR。