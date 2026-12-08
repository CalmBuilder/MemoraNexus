---
hide_table_of_contents: true
---

# Bedrock AgentCore 集成变更日志 {#bedrock-agentcore-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公共 PyPI 或 npm 软件包仓库。

`memoranexus-agentcore` 的历史更新日志。

源代码请参阅 [`memoranexus-integrations/agentcore`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/agentcore).

← [返回主更新日志](/changelog)

## 0.1.3 {#013}

**改进**

- MemoraNexus AgentCore 集成请求现在使用专用的 User-Agent 进行标识。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/nicoloboschi" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/nicoloboschi.png?size=40" alt="@nicoloboschi" width="18" height="18" style={{borderRadius: "50%"}} />@nicoloboschi</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`5d4f5cfcd`

## 0.1.2 {#012}

**错误修复**

- Reflect 召回模式现在返回反思文本，而不是空的记忆上下文。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/rudycelekli" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/rudycelekli.png?size=40" alt="@rudycelekli" width="18" height="18" style={{borderRadius: "50%"}} />@rudycelekli</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`071502981`

## 0.1.1 {#011}

**特性**

- 新增集成，使 MemoraNexus 能够使用 Bedrock AgentCore Runtime 执行记忆操作。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`c91696f5`

**改进**

- 通过引入原生异步客户端和改进的任务跟踪，增强了 AgentCore 集成，以实现更可靠的运行时行为。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/nicoloboschi" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/nicoloboschi.png?size=40" alt="@nicoloboschi" width="18" height="18" style={{borderRadius: "50%"}} />@nicoloboschi</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`b153541e`

以上短提交号仅供追溯，不链接至本项目历史。
