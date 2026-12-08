---
hide_table_of_contents: true
---

# Cursor CLI 集成更新日志 {#cursor-cli-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公共 PyPI 或 npm 软件包仓库。

`memoranexus-cursor-cli` 的历史更新日志。

历史独立集成已退役。当前 [Coding Agents 源码](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/coding-agents/src/cursor-hook.ts)包含 Cursor 支持；安装及真实客户端运行需要单独验证。

← [返回主更新日志](/changelog)

## 0.3.0 {#030}

**错误修复**

- 修复了 Cursor 3.x 转录文件，以便正确解析角色嵌套的代理对话以进行召回和记忆写入。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/bjornmp" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/bjornmp.png?size=40" alt="@bjornmp" width="18" height="18" style={{borderRadius: "50%"}} />@bjornmp</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`84e67efbf`

## 0.2.0 {#020}

**特性**

- 上游当年的记录描述了一个可通过 pip 安装的独立包，包含基于 Python 的安装程序和 CLI。本项目尚未配置对应公开包；当前源码请参见上方 Coding Agents。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/benfrank241" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/benfrank241.png?size=40" alt="@benfrank241" width="18" height="18" style={{borderRadius: "50%"}} />@benfrank241</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`c6dd08944`

## 0.1.0 {#010}

**特性**

- 为 MemoraNexus 添加了 Cursor CLI 集成，包括安装和卸载脚本、会话钩子以及在 Cursor 会话期间保留和回忆记忆的命令。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/Korayem" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/Korayem.png?size=40" alt="@Korayem" width="18" height="18" style={{borderRadius: "50%"}} />@Korayem</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`dbfe83a2`

以上短提交号仅供追溯，不链接至本项目历史。
