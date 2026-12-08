---
hide_table_of_contents: true
---

# AutoGen 集成更新日志 {#autogen-integration-changelog}

本页保留上游历史记录。其版本与提交号不代表 MemoraNexus 已发布对应版本，也不能证明当前兼容性或提供安全保证。

当前源码：[`memoranexus-integrations/autogen`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-integrations/autogen)。本项目尚未配置 MemoraNexus 托管云服务。当前源码的默认 API 地址是 `http://localhost:8888`；显式传入的客户端或配置可以使用其他地址。

← [返回主更新日志](/changelog)

## 0.1.3 {#013}

**历史改进**

- 上游发布记录描述了将其云后端设为默认值并增加有条件运行的端到端测试。这是当时上游实现的记录，不代表本项目有云端服务或已完成当前端到端验证。历史贡献者：[@DK09876](https://github.com/DK09876)。上游短提交号：`0eb40a7c`。

## 0.1.2 {#012}

**历史问题修复**

- 发布记录称，HTTP 请求加入了标识来源的 User-Agent 请求头，以改善兼容性。上游短提交号：`9372462e`。

## 0.1.1 {#011}

**历史功能**

- 上游项目增加了面向智能体工作流的 AutoGen 集成。上游短提交号：`a757765a`。

以上短提交号仅供追溯，不链接至本项目历史。
