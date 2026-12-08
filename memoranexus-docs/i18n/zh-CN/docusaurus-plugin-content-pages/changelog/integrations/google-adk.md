---
hide_table_of_contents: true
---

# Google ADK 集成更新日志 {#google-adk-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公共 PyPI 或 npm 软件包仓库。

`memoranexus-google-adk` 的历史更新日志。

源代码请参阅 [`memoranexus-integrations/google-adk`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/google-adk).

← [返回主更新日志](/changelog)

## 0.1.1 {#011}

**错误修复**

- 通过 Google ADK 集成存储记忆时，保留原始时间戳。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/rudycelekli" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/rudycelekli.png?size=40" alt="@rudycelekli" width="18" height="18" style={{borderRadius: "50%"}} />@rudycelekli</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`8456a7fdc`
- 在短暂故障后重试 Google ADK 记忆库任务设置，以便记忆操作能够自动恢复。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/rudycelekli" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/rudycelekli.png?size=40" alt="@rudycelekli" width="18" height="18" style={{borderRadius: "50%"}} />@rudycelekli</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`81f1c18d0`

## 0.1.0 {#010}

**特性**

- 为 MemoraNexus 添加了 Google ADK 集成，使 MemoraNexus 能够与基于 Google ADK 的智能体协同工作。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`c032a74f`

以上短提交号仅供追溯，不链接至本项目历史。
