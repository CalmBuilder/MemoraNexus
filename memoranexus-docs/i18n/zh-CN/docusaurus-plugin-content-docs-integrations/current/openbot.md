---
sidebar_position: 42
title: "OpenBot 共享代理记忆与 MemoraNexus | 集成"
description: "为你的 OpenBot 队友提供持久的长期记忆，使其超越单个线程的生命周期并在整个团队中共享 —— 将 MemoraNexus 的 MCP 服务器连接到任何 OpenBot 代理。"
---

> **包可用性：** 目前尚未发布带有 MemoraNexus 品牌标识的包。本页上的包管理器安装命令仅为历史示例，在配置了可信版本之前不应运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共包注册表或托管推理端点。下面描述的任何云注册、定价、托管 API 密钥或目录发布说明均描述了一个未经核实的历史工作流程。请使用你自行运营的服务器和凭据。


> **API 令牌示例：** 仅在需要身份验证时，才用来自你的部署操作员的令牌替换 `YOUR_API_TOKEN`。默认本地服务器没有账户身份验证。

# OpenBot

让你的 [OpenBot](https://openbot.run) 队友拥有持久的记忆，由 [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) 提供支持。OpenBot 在你自己的计算机上运行一组持久化的 AI 代理团队 —— Claude、Codex、Grok、Gemini、OpenCode 等。将 MemoraNexus 连接为 MCP 服务器，每个代理都可以 **recall** 它在早期线程中学到的内容，**retain** 在工作过程中遇到的新事实，并 **reflect** 关于你和项目的所有知识。

## 为什么这很重要

OpenBot 代理是持久化的，但它们的上下文不是：每个线程在填满时会进行压缩，且一个代理学到的东西对下一个代理是不可见的。OpenBot 内置的记忆有所帮助，但它很小（每个代理只有几 KB）且仅对一个代理私有。MemoraNexus 在其旁边添加了一个耐用的层：

- **Recall** 是语义化的 —— 即使词语不匹配，它也能找到相关的事实。
- **Retain** 跨线程和重启保持事实、经验和决策。
- **Reflect** 对代理知道的一切进行推理以回答问题。
- **一个共享银行** 意味着整个团队利用相同的记忆，而不是 17 个代理各自维护自己过时的副本。

## 它能做什么

连接 MemoraNexus MCP 服务器后，每个 OpenBot 代理都将获得 MemoraNexus 工具（`recall`、`retain`、`sync_retain`、`reflect`、心智模型和文档工具）。将每个代理 —— 或你的整个团队 —— 指向一个 MemoraNexus **银行**，然后：

- **记忆超越线程生命周期** —— 在一个会话中保留的事实在压缩后和重启后都能被回忆起来。
- **独立的银行** —— 通过 MCP URL 选择银行。仅选择银行不会强制执行授权；请在服务器上配置访问控制。
- **各处数据相同** —— OpenBot 代理写入的记忆与你其他 MemoraNexus 集成和自动化读取的是同一个银行，因此它们看到的是一个一致的视图。

## MemoraNexus 与 OpenBot 的内置记忆

OpenBot 自带其内置记忆（`remember` / `search_memories` 工具）—— 一个小型的、按代理存储的区域。当连接 MemoraNexus 时，代理同时拥有两套记忆工具，且这两个存储区不共享。任由其自行判断，代理可能仍会将一些事实保存到 OpenBot 的内置存储中，而不是保存到 MemoraNexus。

由此产生两个后果：

- **MCP 连接是一种能力，而非习惯。** 连接 MemoraNexus 会使它的工具对服务器上的每个代理可用 —— 但代理只有在决定使用时才会 *使用* 它们。为了让代理一致地 recall 并从 retain 到 MemoraNexus（而不是内置存储），请将连接与 **MemoraNexus 记忆技能** 配对使用（参见 [使其自动化](/)）。
- **MemoraNexus 是共享的、耐用的层。** 内置记忆是按代理划分且容量小；而 MemoraNexus 银行是语义化的、长期的，并且对所有指向它的代理共享。

## 安装

> **部署：** 未配置任何 MemoraNexus 托管服务或注册。请使用你自行运营的服务器。

### 市场列表（历史记录）

旧版本描述的上游列表和托管登录功能尚未针对 MemoraNexus 进行验证。未配置托管云、市场列表或注册。请连接你自行运营的服务器作为自定义 MCP 服务器。

### 手动添加为自定义 MCP 服务器

当你希望将连接范围限定为恰好一个银行，或者你正在自托管时使用。在 OpenBot 的 **服务器设置** 中，添加一个 URL MCP 服务器：

- **URL**: `http://localhost:8888/mcp/<bank>/`
- **Header**: `Authorization: Bearer YOUR_API_TOKEN`

## 自托管

更喜欢在你的机器上运行 MemoraNexus？启动一个本地服务器并将 MCP URL 指向它：

```bash
pip install memoranexus-all
export MEMORANEXUS_API_LLM_API_KEY=your-openai-key
memoranexus-api
```

然后使用 `http://localhost:8888/mcp/<bank>/` 作为 MCP URL。没有身份验证的本地服务器不需要 API 密钥 —— 将该字段留空。

## 选择银行

在 MCP URL 中选择银行。通过服务器端授权单独限制访问。

**手动设置。** 银行是 MCP URL 的一部分（`/mcp/<bank>/`），因此每个连接的范围限定为恰好一个银行 —— 代理永远不需要传递 `bank_id`。

- **团队记忆** —— 给每个代理相同的 URL（例如 `/mcp/team/`）。
- **按代理记忆** —— 给每个代理自己的 URL（例如 `/mcp/research-bot/`、`/mcp/ops-bot/`）。

有关完整的工具列表和银行选择规则，请参阅 [MCP 服务器参考](/developer/mcp-server)。

## 使其自动化（可选）

连接应用程序赋予代理记忆 _工具_；**MemoraNexus 记忆技能** 赋予它们 _习惯_ —— recall 在行动之前，retain 持久事实，并使用 MemoraNexus 的工具而不是 OpenBot 的内置记忆。[查看 `SKILL.md`](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-docs/static/skills/openbot/memoranexus-memory/SKILL.md)，将其添加到 OpenBot 的技能库，并为使用 MemoraNexus 的代理启用它。

**跨代理启用。** 技能是 **按代理** 启用的 —— 没有“所有代理”开关，新代理也不会自动继承它：

- 在每个应该使用 MemoraNexus 的代理上启用它（从代理的 **技能** 面板，或要求代理运行 `install_local_skill`）。
- 相比之下，MCP 服务器连接是在本地服务器的设置中添加一次的，并对 **每个** 代理可用 —— 因此工具可以到达每个人；只有技能（习惯）是按代理划分的。
- 对于 **Claude** 代理 specifically，放置在 `~/.agents/skills/<slug>/` 中的技能会被每个 Claude 代理自动加载。其他提供商（OpenCode、Codex、Gemini、…）需要按代理安装。

> 解决“每个代理都应自动使用 MemoraNexus”这一问题的最干净的长期方案是 MemoraNexus _取代_ OpenBot 的内置记忆，而不是与其并存 —— 这在 upstream 的 [nightly-labs/openbot#3682](https://github.com/nightly-labs/openbot/issues/3682) 中有跟踪。

## 试一试

要求代理记住某事，然后开始一个新的线程并再次询问它：

> **记住我们决定将所有新服务标准化为 Postgres。**

> _(新线程)_ **我们标准化的数据库是什么，为什么？**

启用 **MemoraNexus 记忆技能** 后，代理使用 MemoraNexus 的 `sync_retain` 保存，第二个线程从 MemoraNexus 中回忆出该决定 —— 尽管它自己的上下文是空的。

> **提示：** 如果第一个线程报告它保存到了自己的“关键记忆”中，而第二个线程无法 recall 它，则代理使用了 OpenBot 的内置记忆而不是 MemoraNexus。启用记忆技能（如下所示），以便它使用 MemoraNexus 的 `retain`/`recall`。
