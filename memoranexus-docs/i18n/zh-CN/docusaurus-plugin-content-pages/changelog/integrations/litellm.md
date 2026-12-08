---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="LiteLLM 更新日志" subtitle="memoranexus-litellm — 通过 LiteLLM 实现通用大模型记忆集成。" />

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/litellm`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/litellm)。[集成指南](/sdks/integrations/litellm)。

← [返回主更新日志](/changelog)

## 0.5.5 {#055}

**改进**

- 当时已有受支持的 macOS wheel，因此移除了针对 macOS 的 LiteLLM 限制。 历史贡献者：[@vadimcomanescu](https://github.com/vadimcomanescu)。上游短提交号：`a46635506`。
- 通过要求使用支持 Python 3.14 的 LiteLLM 版本，添加了相应兼容性。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`a514d3962`。
- 更新 LiteLLM 最低版本，以纳入安全修复。 历史贡献者：[@r266-tech](https://github.com/r266-tech)。上游短提交号：`383f0caa1`。

**错误修复**

- 在发生重叠记忆存储或读取失败时，保留每一个对话轮次。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`656d2c248`。
- 对齐 LiteLLM 的 macOS 依赖处理，以防止 Darwin 安装兼容性问题。 历史贡献者：[@cdbartholomew](https://github.com/cdbartholomew)。上游短提交号：`fd6ed9406`。

**其他**

- 上游记录提及其网站地址发生变更；MemoraNexus 官网目前尚未配置。 历史贡献者：[@cdbartholomew](https://github.com/cdbartholomew)。上游短提交号：`268d862d9`。

## 0.5.4 {#054}

**错误修复**

- 通过修正注入模式行为、确保上下文管理器状态正确恢复以及使验证与错误处理保持一致，修复 LiteLLM 集成可靠性。 历史贡献者：[@DK09876](https://github.com/DK09876)。上游短提交号：`dfe74b1d`。

## 0.5.3 {#053}

*此版本仅包含内部维护和基础设施更改。*

## 0.5.2 {#052}

**错误修复**

- 修复在使用流式 LiteLLM 响应时的对话存储问题。 历史贡献者：[@DK09876](https://github.com/DK09876)。上游短提交号：`ac5181f5`。

## 0.5.1 {#051}

**改进**

- 为集成项目添加捆绑的类型信息，以便在使用类型标注的 Python 项目时提供更好的类型检查支持。 （上游短提交号：`d054b884`）
- 通过更新和约束 LiteLLM 依赖项（包括排除已受损的版本）来提高安全性和稳定性。 （上游短提交号：`8a2388a4`）

**错误修复**

- 在所有 HTTP 请求上设置标识性的 User-Agent 标头，以提高与提供者和代理的兼容性。 （上游短提交号：`9372462e`）

## 0.5.0 {#050}

**功能**

- 在使用 LiteLLM 包装器集成时添加流支持。 （上游短提交号：`665877bb`）
- 添加异步写入和认知反思（Reflect）支持，并整理 LiteLLM 集成 API。 （上游短提交号：`1d4879a2`）
- MemoraNexus LiteLLM 集成实现的初始版本。 （上游短提交号：`dfccbf29`）

**改进**

- 通过 LiteLLM 集成支持发送标签和任务元数据，以改善记忆组织和检索。 （上游短提交号：`f3c5a9c1`）

**错误修复**

- 当未提供显式的 MemoraNexus 查询时，集成现在使用最新的用户消息作为查询，以避免遗漏或空的记忆查询。 （上游短提交号：`5e8952c5`）
- 通过在 LiteLLM 集成中将配置的 api_key 传递给 MemoraNexus 客户端，修复 API 密钥处理问题。 （上游短提交号：`c0ca9b02`）

以上短提交号仅供追溯，不链接至本项目历史。
