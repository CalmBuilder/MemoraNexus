<div align="center">

<img src="./memoranexus-docs/static/img/memoranexus-logo.svg" alt="MemoraNexus" width="620" />

# MemoraNexus · 记忆中枢

**企业级统一智能记忆引擎 · Enterprise Unified Memory Engine**

**Remember. Reflect. Evolve.**  
让记忆沉淀，让智能进化。

**当前版本：v1.0.0**

[GitHub 仓库](https://github.com/CalmBuilder/MemoraNexus)

</div>

MemoraNexus 为 AI 应用和智能体提供持久化的记忆能力：把输入内容保存为可检索的记忆，在需要时召回相关信息，并结合模型进行归纳和反思。它可以与 SemaNexus 等系统配合：SemaNexus 帮助 AI 理解数据，MemoraNexus 帮助 AI 积累经验。

## 核心能力

- **记忆沉淀（Retain）**：接收文本及文档，按配置拆分内容、提取事实和实体并建立关联。
- **记忆召回（Recall）**：结合语义、关键词、关系和时间等方式检索，按配置重新排序。
- **认知反思（Reflect）**：结合已有记忆和大模型生成回答，支持记忆总结与长期知识组织。
- **记忆库隔离**：通过独立的记忆库组织不同用户、应用或智能体的数据。
- **开放接入**：提供 HTTP API、MCP、管理界面和多语言客户端；项目也保留原有集成与启动方式。

实际启用的能力取决于模型、扩展和部署配置。初始的无大模型模式仅保存文本分块，不能进行大模型事实提取或反思。

![MemoraNexus 用户记忆工作流程](memoranexus-docs/static/img/per-user-memory-howto-brand.png)

上图为简化流程；除 Python 和 JavaScript SDK 外，也可以通过 HTTP API 接入。用户标识可用于组织和筛选记忆，本身不代替身份认证或授权。

## 组件命名

| 名称 | 职责 |
| --- | --- |
| `memoranexus-api` | API 服务与记忆操作入口 |
| `memoranexus-console` | Web 管理界面 |
| `memoranexus-core` | 记忆处理、检索和存储核心 |
| `memoranexus-mcp` | MCP 接入 |
| `memoranexus-sdk` | 应用接入的客户端 SDK |

## 快速启动

前提：Linux、Python 3.11、[uv](https://docs.astral.sh/uv/)、Node.js/npm、Docker 和 Docker Compose。首次启动需要联网安装依赖和下载多语言向量模型。 默认模型下载地址使用 `https://hf-mirror.com`，可通过 `.env.memoranexus` 中的 `HF_ENDPOINT` 修改。

```bash
./app.sh start
```

首次启动会创建仅当前用户可读取的 `.env.memoranexus`，构建并启动生产模式的管理界面，并使用 `pgvector/pgvector:pg17` 启动本项目独立的 PostgreSQL 实例。管理界面每次重新启动时会重新构建，因此第一次启动和重启可能需要一些时间。数据库使用单独的数据卷，不会连接或修改其他项目的数据库。新工作区的容器项目名按目录区分；若已有同名容器属于其他工作区，或现存数据卷无法确认归属，脚本会拒绝自动接管。`stop` 不删除数据卷。

官网、云服务和镜像仓库暂未配置。其他容器部署方式需自行构建镜像并显式提供镜像地址，不能把示例当作已发布的镜像。

用户记忆流程图及已发现的 291 项历史图片已按新品牌重绘或重新截图；第三方界面以历史示意保留，不能代表相关接入已验证。含旧品牌的演示视频已移除并标记待重录。详情见 [品牌图片替换清单](docs/品牌图片替换清单.md)。历史文档中的性能数据尚未按当前版本重新验证。

- 管理界面：<http://127.0.0.1:9999>
- API 文档：<http://127.0.0.1:8888/docs>
- PostgreSQL：`127.0.0.1:55434`，密码保存在 `.env.memoranexus`

API 和管理界面默认监听 `0.0.0.0`，可从宿主机或网络中使用对应机器的 IP 访问上述端口；PostgreSQL 仍只映射到本机。当前默认未启用账号鉴权，网络可访问者可能读取或修改记忆，请按实际网络环境配置访问限制。若只允许本机访问，可在 `.env.memoranexus` 中设置 `MEMORANEXUS_API_HOST=127.0.0.1` 和 `MEMORANEXUS_CP_HOSTNAME=127.0.0.1`，然后执行 `./app.sh restart`。

项目仍保留 `npm run dev -w memoranexus-console` 开发入口。开发服务会自动允许本机网卡 IP 和主机名；若通过反向代理或容器外部域名访问，可在启动开发服务时设置 `MEMORANEXUS_ALLOWED_DEV_ORIGINS=console.example.com`。多个主机名或 IP 使用英文逗号分隔，不要填写协议、端口或通配符。此设置仅用于开发服务，不影响 `app.sh` 的生产服务。

```bash
./app.sh status          # 查看状态
./app.sh logs api        # 查看 API 日志；也可用 console 或 db
./app.sh restart         # 重启
./app.sh stop            # 停止服务，保留 PostgreSQL 数据卷
```

端口、数据库与模型配置写在 `.env.memoranexus`。需要使用现有数据库时，设置 `MEMORANEXUS_API_DATABASE_URL`；数据库必须支持 pgvector，服务启动时会运行数据库迁移。建议使用专门的数据库，不要指向其他应用正在使用的数据库。

### 配置大模型

首次启动默认使用本地多语言向量模型，且大模型提供方为 `none`，方便先运行和检查服务。要使用事实提取和反思，请在 `.env.memoranexus` 中配置真实服务，例如：

```bash
MEMORANEXUS_API_LLM_PROVIDER=openai
MEMORANEXUS_API_LLM_API_KEY='替换为自己的密钥'
MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini
```

使用 OpenAI 兼容接口时还需设置 `MEMORANEXUS_API_LLM_BASE_URL`。如果模型的最大输出长度低于默认值，请按模型能力设置 `MEMORANEXUS_API_RETAIN_MAX_COMPLETION_TOKENS`；它应大于分块大小。修改后执行 `./app.sh restart`。不要将含密钥的本机配置提交到版本库。

## 界面语言

管理界面首次打开默认使用简体中文，可通过语言菜单切换为英语、西班牙语、法语、德语、葡萄牙语、日语、韩语、繁体中文或繁体粤语；选择会在当前浏览器中保存。嵌入式控制台默认使用简体中文，支持切换为英语。

独立文档站默认简体中文，可切换英文；已翻译核心页面，其他历史内容暂时显示英文并有提示。命令行按要求保持英文；部分后端返回的原始诊断详情会保留原文，以便排查问题。

## 项目结构

| 目录 | 作用 |
| --- | --- |
| `memoranexus-core/` | API 与记忆引擎 |
| `memoranexus-console/` | Next.js 管理界面 |
| `memoranexus-clients/` | Python、TypeScript、Go 和 Rust 客户端 |
| `memoranexus-docs/` | 文档站和品牌素材 |
| `memoranexus-integrations/` | 智能体框架与工具集成 |
| `memoranexus-system-tests/` | 端到端系统测试 |
| `scripts/dev/` | 原有开发环境启动脚本 |

原有开发启动入口 `./scripts/dev/start.sh` 仍然保留，使用前请按 `.env.example` 准备 `.env` 和相应依赖。

首次使用文档站时，需在仓库根目录执行 `npm install --workspace=memoranexus-docs --ignore-scripts` 安装依赖。随后可通过 `./scripts/dev/start-docs.sh --serve` 构建并同时提供中英文，默认监听 `0.0.0.0:3000`。可设置 `MEMORANEXUS_DOCS_HOST=127.0.0.1` 和 `MEMORANEXUS_DOCS_PORT` 修改监听地址与端口。原有不带参数的启动方式仍用于开发，每次只提供一种语言。

二次开发、数据迁移和上游同步的说明见 [项目分析与二次开发指南](docs/项目分析与二次开发指南.md)。

## 许可证

本项目采用 [MIT License](LICENSE)，按已获得的版权授权使用 MemoraNexus 贡献者署名。
