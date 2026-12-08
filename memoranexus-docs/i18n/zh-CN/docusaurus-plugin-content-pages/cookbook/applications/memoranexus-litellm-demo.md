---
sidebar_position: 9
---

> **软件包获取：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码包。本项目尚未配置可信的公共 PyPI 或 npm 发布仓库；请使用可信软件源或从源码构建，并单独验证各项集成。

# 记忆方案对比示例 {#memory-approaches-comparison-demo}

:::warning 历史应用，源码未提供
本页介绍的是一个历史 Streamlit 对比应用。当前仓库没有提供该独立应用的源码、`run.sh` 和分发地址，因此无法在此验证应用及其并排对比结果。旧的 `memoranexus:local` 镜像和启动命令不能作为现成发行物直接使用。下面介绍的是对比思路，不能证明某种方法总是更准确、更快或更省钱。
:::

大模型应用可以用不同方式处理过去的信息：只发送当前请求、附带对话历史，或检索先前存储的记忆。无论采用哪种方式，最终发送给模型的内容都由应用决定。

## 快速开始 {#quick-start}

在支持的 Linux 机器上，按照[安装指南](/developer/installation)准备源码和带 pgvector 的 PostgreSQL，然后在项目根目录启动 MemoraNexus 服务：

```bash
./app.sh start
```

该命令启动 MemoraNexus 服务和管理界面，**不会**启动上述缺失的 Streamlit 应用。你可以使用[业务场景和示例](/developer/business-scenarios)中的虚构数据体验当前记忆流程，并在自己的部署环境中核对结果。

`app.sh` 首次生成配置时，语言模型提供方默认为 `none`。此时可以按文本分块写入；事实提取和 Reflect 需要另行配置可用的语言模型。已有配置可能不同。语言模型、嵌入模型和其他外部服务可能产生费用，启用前请查看[配置说明](/developer/configuration)。

## 这个示例想说明什么 {#what-this-demo-shows}

### 传统做法需要考虑的问题 {#the-problem-with-traditional-approaches}

| 方式 | 交给模型的信息 | 需要考虑的问题 |
|---|---|---|
| 不保存历史 | 当前请求，以及应用明确提供的其他上下文。 | 如果应用没有另行提供，模型无法使用更早的对话。 |
| 对话历史 | 应用按策略保留的部分或全部先前消息。 | 上下文限制或应用策略可能要求截断；更长的提示词也可能增加费用。 |
| MemoraNexus 记忆 | 应用先存入内容，在后续请求时按需召回相关记忆。 | 结果取决于写入是否完成、查询、配置、权限和已有数据；可能漏掉相关内容，也可能召回无关内容。 |

### 核心思路 {#key-insight}

旧说明提出只保留四条消息来演示截断。这是人为设置的演示条件，不是性能基准，也不是通用的上下文上限。记忆召回可能帮助找到较早的信息，但不能保证找全或被模型正确使用。

## 如何验证对比思路 {#testing-the-demo}

原来的对比界面不可用。如果要自行设计类似实验，可以新建隔离的测试记忆库，写入“林岚是一名数据分析师”“林岚偏好 Python”等虚构信息，然后询问她偏好的编程语言。将原始内容、已存记忆、召回结果和最终回答逐一对照；使用异步写入时，先确认任务完成，再检查召回结果。

为了公平比较，请记录每种方式实际提供给模型的上下文，并用相同问题重复测试。根据自己的部署测量回答准确性、耗时和实际 token 或服务费用，不要预设结果。[业务场景](/developer/business-scenarios)提供当前示例，其中的预期效果仍需在自己的系统中验证。

## 原示例功能 {#features}

历史页面描述过三栏对比、上下文调试面板、记忆搜索、历史消息数量设置，以及通过 LiteLLM 选择模型。由于应用缺失，本项目无法验证这些界面功能。仓库包含 [LiteLLM 集成](/sdks/integrations/litellm)，但仍需单独验证集成及其依赖。

## 准备条件 {#prerequisites}

运行当前服务时，请参照安装和配置文档准备受支持的 Linux、带 pgvector 的 PostgreSQL，以及所选业务流程需要的嵌入或语言模型服务。部分操作和集成还需要额外凭据或依赖。请使用虚构数据和隔离测试库，并在部署中落实身份认证与访问授权。

## 配置和启动 {#setup}

### 历史 run.sh {#using-runsh-recommended}

旧页面提到一个负责检查依赖并启动对比应用的 `run.sh`。当前仓库未提供该脚本，不能认为历史命令可以直接运行。

### 历史手动安装方式 {#manual-setup}

旧说明还引用了 Streamlit 的 `app.py` 和软件包安装命令。独立应用源码未提供，项目也未配置可信的公共 PyPI 或 npm 发布仓库；仅安装依赖无法还原该应用。可查看 GitHub Release，或从源码构建所需软件包并验证依赖。

### 启动 MemoraNexus 服务 {#starting-memoranexus-server}

按上文使用 `./app.sh start` 启动当前服务。旧文档中的本地 Docker 镜像名称不是已发布的镜像来源；请使用当前安装说明以及自己可信的镜像或配置。

## 配置 {#configuration}

### 原侧边栏选项 {#sidebar-options}

旧页面描述了提供方与模型选择、保留的历史消息数量、API 地址、记忆库和实体标识、召回预算以及生成参数。这些是历史界面说明，不代表当前管理界面已具备相同控件。记忆库 ID 和标签用于组织或筛选数据，不能替代授权；访问控制需要单独配置和实施。

## 模型示例 {#supported-models}

历史应用曾列出以下模型名称。提供方或模型可能已变化或下线，具体可用性、凭据、费用和兼容性应向所选服务及集成分别核实。本项目尚未配置托管模型服务。

### OpenAI {#openai}

历史名称示例：`gpt-4o`、`gpt-4o-mini`、`gpt-4-turbo`、`gpt-4` 和 `gpt-3.5-turbo`。

### Anthropic {#anthropic}

历史名称示例：`claude-3-5-sonnet-20241022`、`claude-3-5-haiku-20241022`、`claude-3-opus-20240229` 和 `claude-3-sonnet-20240229`。

### Groq {#groq}

历史名称示例：`groq/llama-3.1-70b-versatile`、`groq/llama-3.1-8b-instant` 和 `groq/mixtral-8x7b-32768`。

## 环境变量 {#environment-variables}

旧应用提到 `OPENAI_API_KEY`、`ANTHROPIC_API_KEY`、`GROQ_API_KEY` 和 `MEMORANEXUS_URL`。这些名称属于历史示例，不能当作当前服务的完整配置。请查看当前[配置参考](/developer/configuration)和集成文档，通过部署环境的安全方式提供凭据，不要把真实密钥放进截图或共享文件。

## 常见问题 {#troubleshooting}

### MemoraNexus 服务没有响应 {#memoranexus-server-not-responding}

使用 `./app.sh status` 和 `./app.sh logs` 检查服务状态和日志，核对配置的地址、数据库是否就绪以及认证要求，再进行重试。单独启动服务无法恢复缺失的旧版 Streamlit 界面。

### 未安装 memoranexus-litellm {#memoranexus-litellm-not-installed}

仓库中有集成源码，但旧的公共软件包安装命令不是本项目已配置的发布渠道。请参照[集成指南](/sdks/integrations/litellm)，使用可信来源或自行构建并验证的软件包。

### API 密钥错误 {#api-key-errors}

核对配置的提供方、凭据来源和权限，不要打印或分享密钥。不同服务可能使用不同凭据；启用模型可能产生费用。

## 相关资料 {#related}

- [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus)：项目源码仓库。
- [memoranexus-litellm](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/litellm)：LiteLLM 集成源码。

## 许可证 {#license}

MIT
