---
hide_table_of_contents: true
---

# n8n 集成更新日志 {#n8n-integration-changelog}

本页保留上游历史记录。版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。以下条目描述的是上游当时的变更。

当前源码：[`memoranexus-integrations/n8n`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/n8n)。[集成指南](/sdks/integrations/n8n)。

← [返回主更新日志](/changelog)

## 0.1.4 {#014}

**改进**

- n8n 集成现在使用专用的 User-Agent 来标识其请求，从而改善服务端的请求归因和支持能力。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`5d4f5cfcd`。

## 0.1.3 {#013}

**改进**

- 通过移除对 MemoraNexus 客户端的运行时依赖并改为直接发起 HTTP 请求，提高了 MemoraNexus n8n 节点的可靠性和兼容性。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`e18ab10a`。

## 0.1.2 {#012}

**错误修复**

- 将 n8n MemoraNexus 集成与最近的配置更改同步，以保持文档和节点行为的一致性。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`23dc07b0`。

## 0.1.1 {#011}

**功能**

- 添加了 n8n 社区节点包，将 MemoraNexus Memory 集成到 n8n 工作流中。 历史贡献者：[@benfrank241](https://github.com/benfrank241)。上游短提交号：`c1eaf711`。

**错误修复**

- 修复了 n8n MemoraNexus 节点打包与认证，使其能正确加载并发送正确的授权头。 历史贡献者：[@nicoloboschi](https://github.com/nicoloboschi)。上游短提交号：`ad4c0e77`。

以上短提交号仅供追溯，不链接至本项目历史。
