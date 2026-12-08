---
hide_table_of_contents: true
---

# GitHub Copilot CLI 集成更新日志 {#github-copilot-cli-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。

当前工作树没有独立的 `memoranexus-integrations/copilot-cli` 目录。[Coding Agents 源码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents/src)包含 Copilot CLI 钩子；本次审核未验证安装及与真实 Copilot CLI 客户端的端到端运行。

← [返回主更新日志](/changelog)

## 0.1.0 {#010}

**历史功能**

- 上游项目增加了 GitHub Copilot CLI 集成钩子，目的是在 Copilot 会话中自动捕获和召回记忆。 历史贡献者：[@ScottGuymer](https://github.com/ScottGuymer)。上游短提交号：`6500944c7`（仅供追溯，不链接至本项目历史）。
