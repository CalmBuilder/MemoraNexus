---
hide_table_of_contents: true
---

# openai-agents 集成变更日志 {#openai-agents-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公共 PyPI 或 npm 软件包仓库。

`memoranexus-openai-agents` 的历史更新日志。

源代码请参阅 [`memoranexus-integrations/openai-agents`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/openai-agents).

← [返回主更新日志](/changelog)

## 0.1.2 {#012}

**改进**

- 上游历史记录描述了云端后端及受条件控制、涉及真实模型的端到端测试；本项目目前没有配置 MemoraNexus 托管云服务。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`c01fc12f`

## 0.1.1 {#011}

**改进**

- 文档和测试优化：更正了 openai-agents SDK 版本要求，添加了 `memory_instructions()` 到 README 和 API 参考内容，在 README（错误处理、记忆库生命周期、多代理工作流）中添加了生产模式部分，并添加了专用 `test_config.py` 覆盖默认值、配置、环境变量回退以及重置。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`52c148c2`

## 0.1.0 {#010}

**特性**

- 新增与 OpenAI Agents SDK 的集成，用于 MemoraNexus 的 AI 记忆工作流。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`b8da88c8`

以上短提交号仅供追溯，不链接至本项目历史。
