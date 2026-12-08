---
sidebar_position: 8
---

# Go 记忆增强型 API {#go-memory-augmented-api}


:::warning 历史示例：应用源码未提供
本仓库不包含这个独立应用，也没有配置外部示例仓库。下方命令、输出和效果是历史资料，不能直接从当前源码目录运行，本次也未完成端到端验证。部分命令使用固定记忆库 ID 或可能覆盖本地文件，模型调用可能产生费用；记忆库名称和标签不能代替身份认证或授权。历史 Docker 端口映射可能将服务暴露到网络，应配置认证并限制访问。相关适配器源码可能仍在本仓库。

如需使用当前项目进行 API 实操，请查看[业务场景与使用示例](/developer/business-scenarios)和 [API 快速开始](/developer/api/quickstart)。
:::


一个展示 MemoraNexus 实现按用户记忆分库的 Go HTTP 微服务。记住每个用户的技术栈、已解决的问题和偏好，以提供个性化帮助。

## 特性 {#features}

- 🔐 **按用户隔离**：每个用户拥有自己的记忆库
- 🧠 **上下文感知响应**：使用召回+反思生成个性化答案
- 🏃 **即时记忆**：后台协程存储交互内容，不阻塞响应
- 🏷️ **基于标签的分区**：按类型组织记忆（项目、调试、偏好）

## 设置 {#setup}

### 1.启动 MemoraNexus {#1-start-memoranexus}

```bash
export OPENAI_API_KEY=your-key

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=o3-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

### 2.运行服务 {#2-run-the-service}

```bash
go run main.go
```

### 3.试用一下 {#3-try-it-out}

```bash
# Store memories
curl -s localhost:8080/learn -d '{
  "user_id": "alice",
  "content": "I am building a Go microservice with gRPC and PostgreSQL",
  "tags": ["project"]
}'

curl -s localhost:8080/learn -d '{
  "user_id": "alice",
  "content": "I prefer structured logging with slog over zerolog",
  "tags": ["preferences"]
}'

# Ask questions (uses recall + reflect)
curl -s localhost:8080/ask -d '{
  "user_id": "alice",
  "query": "What tech stack am I using?"
}' | jq .

# Raw memory recall
curl -s "localhost:8080/recall/alice?q=database" | jq .
```

## API 端点 {#api-endpoints}

- `POST /learn` \- 为用户存储新信息
- `POST /ask` \- 使用用户的记忆提出问题
- `GET /recall/{userID}?q=query` \- 直接记忆召回
- `GET /health` \- 健康检查

## 关键模式 {#key-patterns}

**按用户划分的记忆库**: 每个用户获得一个隔离的记忆库（`user-alice`, `user-bob`)

**异步记忆存储**: 交互存储在后台 goroutine 中：

```go
go func() {
    bgCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()

    retainReq := memoranexus.RetainRequest{
        Items: []memoranexus.MemoryItem{{
            Content: interaction,
            Context: *memoranexus.NewNullableString(memoranexus.PtrString("Q&A interaction")),
        }},
    }
    client.MemoryAPI.RetainMemories(bgCtx, bankID).RetainRequest(retainReq).Execute()
}()
```

**基于标签的过滤**按类型在记忆库内划分记忆以进行范围检索

## 了解更多 {#learn-more}

- [Go SDK 文档](/sdks/go)
- [MemoraNexus 仓库](https://github.com/CalmBuilder/MemoraNexus)
