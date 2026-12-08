---
title: "将 ChatGPT 和 Perplexity 连接到 MemoraNexus"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [integrations, chatgpt, perplexity, guide]
description: "了解通过 MCP 连接记忆服务时的地址、认证和验证前提。"
image: /img/guides/guide-connect-chatgpt-and-perplexity-to-memoranexus-brand.svg
hide_table_of_contents: true
---

> **部署说明：** 项目目前没有配置 MemoraNexus 托管云服务。本文介绍接入思路；实际可用的连接器、认证方式和操作入口取决于客户端版本、账号及你的部署。

![将 ChatGPT 和 Perplexity 连接到 MemoraNexus](/img/guides/guide-connect-chatgpt-and-perplexity-to-memoranexus-brand.svg)

如果客户端支持远程 MCP，可以把它连接到你管理的 MemoraNexus 服务，让它在合适的时候调用记忆工具。先阅读 [ChatGPT 集成说明](/sdks/integrations/chatgpt)、[Perplexity 集成说明](/sdks/integrations/perplexity)和 [MCP 服务文档](/developer/mcp-server)；有关项目其他能力，请查看[文档首页](/)。

<!-- truncate -->

## 快速了解 {#the-quick-answer}

- MemoraNexus 提供按记忆库访问的 MCP 接口。是否支持远程连接和写入，取决于客户端的功能与权限。
- 云端客户端无法直接访问你电脑上的 `localhost`。你需要为客户端提供可访问的安全地址，或使用客户端支持的安全隧道。
- 默认 MCP 接口可能没有启用认证；对外开放之前，应按部署方式配置访问控制。OAuth 需要另行配置，不能假定安装后自动可用。
- 可以先为两个工具使用不同的记忆库，再根据需要选择是否共享。

## 准备连接所需的信息 {#what-changed-in-the-docs}

先启动自己的服务并确认 MCP 已启用。下面的地址适合在运行服务的机器上做本地测试：

```text
http://localhost:8888/mcp/default/
```

这里的 `default` 是记忆库 ID。这个本地地址不是公网地址，也不是项目提供的托管服务。若使用远程客户端，请改为你实际部署的地址，并检查认证、权限和网络连通性。

## 连接 ChatGPT {#connect-chatgpt-first}

按照 [OpenAI 的自定义 MCP 连接说明](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)检查账号或工作区权限，然后提供可访问的 MCP 地址和实际配置的认证方式。连接并不保证每次对话都会调用工具；可以明确告诉助手哪些信息值得记住、回答前何时需要查找记忆。

先在隔离测试库中让助手保存一条测试事实，再在新对话里请求它查找该事实。核对它实际调用了工具并返回正确内容后，再考虑接入真实资料。

## 连接 Perplexity {#connect-perplexity-second}

如果你的 Perplexity 账号提供自定义远程连接器，可按其当前设置流程填写同一个服务地址或另一个记忆库地址。可用套餐、入口和认证方式可能变化，请以客户端当前说明为准；该部署不预设 OAuth 服务。

连接后同样用独立的测试事实验证写入和召回。关于具体选项，可参考 [Perplexity 集成说明](/sdks/integrations/perplexity)。

## 选择独立或共享记忆库 {#decide-whether-you-want-separate-or-shared-memory}

不同工具使用独立库，可以减少数据混合；使用同一个库，则可以共享项目背景和决策。先根据实际授权关系选择，再配置访问控制。记忆库 ID 只是选择资源的标识，不自动完成用户认证。

## 排查首次连接 {#troubleshooting-the-first-connection}

- **无法连接**：检查客户端能否访问实际地址；云端服务不能直接访问你机器上的 `localhost`。
- **认证失败**：检查客户端要求的认证方式与服务端、代理或身份提供方的实际配置是否一致。
- **工具没有被调用**：检查客户端是否启用该工具，并明确请求一次记忆写入或查找。
- **结果为空**：检查使用的记忆库、已有内容和标签筛选，再对照 [MCP 服务文档](/developer/mcp-server)。

## 常见问题 {#faq}

### 一定不需要 API 密钥吗？ {#do-i-need-api-keys-inside-chatgpt-or-perplexity}

不一定。所需凭据取决于你的服务和客户端支持的认证方式；OAuth 并非默认自动配置。

### 应立即启用自动记忆吗？ {#should-i-enable-automatic-retention-immediately}

建议先用测试库确认写入和召回，再决定是否让助手主动保存信息。优先保存长期有用的事实、决定和约束；是否调用工具由客户端和模型决定。

### 先连接哪个工具？ {#which-tool-should-i-wire-up-first}

先选择你最常使用、并且当前账号支持自定义 MCP 连接的工具。确认单个连接可用后，再配置第二个。

## 下一步 {#next-steps}

- [ChatGPT 集成说明](/sdks/integrations/chatgpt)
- [Perplexity 集成说明](/sdks/integrations/perplexity)
- [MCP 服务文档](/developer/mcp-server)
- [文档首页](/)
