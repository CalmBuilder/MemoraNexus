---
hide_table_of_contents: true
---

# LlamaIndex 集成变更日志 {#llamaindex-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公共 PyPI 或 npm 软件包仓库。

`memoranexus-llamaindex` 的历史更新日志。

源代码请参阅 [`memoranexus-integrations/llamaindex`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/llamaindex).

← [返回主更新日志](/changelog)

## 0.1.5 {#015}

**改进**

- 用带门控的端到端测试套件替换了已弃用的手动测试，在不要求每次运行都使用真实 LLM 的情况下提升了集成可靠性。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`ed34756c`

**错误修复**

- 上游历史记录描述了默认使用其云服务；本项目目前没有配置 MemoraNexus 托管云服务。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/DK09876" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/DK09876.png?size=40" alt="@DK09876" width="18" height="18" style={{borderRadius: "50%"}} />@DK09876</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`ed34756c`

## 0.1.4 {#014}

**改进**

- 所有 HTTP 请求现在都包含一个一致的标识 User-Agent 标头。 (`9372462e`)
- 通过在包中提供 PEP 561 标记文件，改进了 Python 类型检查支持。 (`d054b884`)
- 更新依赖项以解决严重和高危安全漏洞。 (`ee4510a7`)

## 0.1.3 {#013}

**错误修复**

- 修复了与文档 ID、记忆 API 以及 ReAct 跟踪处理相关的 LlamaIndex 集成问题，以提高可靠性和正确性。 (`d93dfea8`)

## 0.1.2 {#012}

**特性**

- 为 MemoraNexus 添加了 LlamaIndex 集成。 (`2d787c4f`)

以上短提交号仅供追溯，不链接至本项目历史。
