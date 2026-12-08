---
hide_table_of_contents: true
---

import PageHero from '@site/src/components/PageHero';

<PageHero title="Vercel AI SDK 更新日志" subtitle="@memoranexus/ai-sdk — 用于 Vercel AI SDK 的记忆集成" />

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。本项目尚未配置可信的公共 PyPI 或 npm 软件包仓库。

[← Vercel AI SDK 集成](/sdks/integrations/ai-sdk)

## 0.5.3 {#053}

*此版本仅包含内部维护和基础设施更改。*

## 0.5.2 {#052}

**错误修复**

- Recall 结果现在保留调用方请求的源块。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/rudycelekli" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/rudycelekli.png?size=40" alt="@rudycelekli" width="18" height="18" style={{borderRadius: "50%"}} />@rudycelekli</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`f3fa28166`

## 0.5.1 {#051}

**错误修复**

- 修复 AI-SDK Reflect（认知反思）工具类型定义，以匹配 OpenAPI 规范，从而实现更可靠的集成行为。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/nicoloboschi" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/nicoloboschi.png?size=40" alt="@nicoloboschi" width="18" height="18" style={{borderRadius: "50%"}} />@nicoloboschi</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`3d6b3805`

## 0.5.0 {#050}

**错误修复**

- 提高与 MemoraNexus 客户端 v0.5.2 的兼容性，以防止在使用 AI SDK 时出现集成不匹配的情况。<span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span><a href="https://github.com/nicoloboschi" target="_blank" rel="noopener noreferrer" style={{color: "var(--ifm-color-primary)", textDecoration: "none", display: "inline-flex", alignItems: "center", gap: "4px", verticalAlign: "middle"}}><img src="https://github.com/nicoloboschi.png?size=40" alt="@nicoloboschi" width="18" height="18" style={{borderRadius: "50%"}} />@nicoloboschi</a><span style={{color: "var(--ifm-color-emphasis-500)", margin: "0 0.3em"}}>·</span>`bca87412`

## 0.4.20 {#0420}

**特性**

- 为 MemoraNexus 添加 AI SDK 集成。（`7e339e16`)
- 为 TypeScript 客户端添加 Deno 兼容性。(`72c25c97`)

**改进**

- 改进 AI SDK 工具支持，使集成更强大且可靠。(`d06a0259`)

**错误修复**

- 通过解决影响集成的依赖漏洞进行安全修复。(`b6a4f17c`)

以上短提交号仅供追溯，不链接至本项目历史。
