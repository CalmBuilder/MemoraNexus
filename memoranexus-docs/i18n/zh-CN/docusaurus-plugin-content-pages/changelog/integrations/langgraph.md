---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="LangGraph 更新日志" subtitle="memoranexus-langgraph — LangGraph 与 LangChain 记忆集成。" />

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/langgraph`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/langgraph)。[集成指南](/sdks/integrations/langgraph)。

← [返回主更新日志](/changelog)

## 0.3.1 {#031}

**错误修复**

- 当对话轮次没有新的用户输入时，清除过期的已召回记忆上下文，防止重用陈旧的记忆。 历史贡献者：[@rudycelekli](https://github.com/rudycelekli)。上游短提交号：`7ba944aa4`。

## 0.3.0 {#030}

**错误修复**

- 修复 LangGraph 集成以从配置中正确加载工具记忆库 ID，从而改进工具选择和执行。 历史贡献者：[@koriyoshi2041](https://github.com/koriyoshi2041)。上游短提交号：`760bfc744`。

## 0.2.0 {#020}

**重大变更**

- 更新了 LangGraph 集成 API，移除了基于旧版 BaseStore 的存储，并调整了节点和工具以使用新的记忆指令流程。 历史贡献者：[@DK09876](https://github.com/DK09876)。上游短提交号：`b67e813a`。

**改进**

- 通过修复图节点并添加扩展的端到端和流程测试，提高了 LangGraph 集成的可靠性。 历史贡献者：[@DK09876](https://github.com/DK09876)。上游短提交号：`b67e813a`。

## 0.1.2 {#012}

**改进**

- 改进了 Python 对 MemoraNexus LangGraph 集成的类型支持（添加了 PEP 561 `py.typed` 标记），以便类型检查器能正常工作。（上游短提交号：`d054b884`）
- 更新依赖项以解决 MemoraNexus LangGraph 集成中的严重和高危安全漏洞。 （上游短提交号：`ee4510a7`）

**错误修复**

- 来自 MemoraNexus LangGraph 集成的所有 HTTP 请求现在都包含一个一致的标识性 User-Agent 标头。 （上游短提交号：`9372462e`）

## 0.1.1 {#011}

**功能**

- 为 MemoraNexus 添加了 LangGraph 集成。 （上游短提交号：`b4320254`）

以上短提交号仅供追溯，不链接至本项目历史。
