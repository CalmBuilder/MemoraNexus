---
sidebar_position: 3
---

# Go 客户端 {#go-client}

MemoraNexus API 的官方 Go 客户端，使用 [OpenAPI Generator](https://github.com/OpenAPITools/openapi-generator) 根据 OpenAPI 3.1 规范生成。

import CodeSnippet from '@site/src/components/CodeSnippet';
import quickstartGo from '!!raw-loader!@site/examples/api/quickstart.go';

## 安装 {#installation}

```bash
go get github.com/CalmBuilder/MemoraNexus/memoranexus-clients/go
```

需要 Go 1.23 或更高版本。

## 快速入门 {#quick-start}

使用 Retain 或 Reflect 前，请先配置大语言模型（LLM）。如果 API 要求身份验证，请设置 `MEMORANEXUS_API_KEY`。共享示例会使用一个随机命名的记忆库并输出其 ID，但不会自动删除；确认 ID 后，请使用已完成身份验证的客户端显式清理。请使用一次性记忆库，因为反复写入同一文档 ID 可能会替换原内容。

<CodeSnippet code={quickstartGo} section="quickstart-full" language="go" />

## API 结构 {#api-structure}

Go 客户端通过结构化命名空间提供对所有 MemoraNexus API 操作的访问：

- **`client.MemoryAPI`** \- Retain、Recall、Reflect 操作
- **`client.BanksAPI`** \- 记忆库管理
- **`client.DirectivesAPI`** \- 指令管理
- **`client.MentalModelsAPI`** \- 心智模型管理
- **`client.DocumentsAPI`** \- 文档操作
- **`client.EntitiesAPI`** \- 实体操作
- **`client.OperationsAPI`** \- 异步操作监控

## 使用可空字段 {#working-with-nullable-fields}

Go 客户端的可选字段使用 `NullableString`、`NullableTime` 等可空类型：

<CodeSnippet code={quickstartGo} section="nullable-fields" language="go" />

## 错误处理 {#error-handling}

<CodeSnippet code={quickstartGo} section="error-handling" language="go" />

## 更多示例 {#more-examples}

所有操作的详细示例请参见：
- [Python SDK 文档](./python.mdx) \- API 概念相同
- [Node.js SDK 文档](./nodejs.mdx) \- API 概念相同
- [OpenAPI 规范](/openapi.json) \- 完整的 API 参考
