---
sidebar_position: 13
---

# Sanity CMS 博客记忆 {#sanity-cms-blog-memory}


:::warning 历史示例
本仓库不包含 Sanity 同步应用及其脚本；以下内容是未经验证的集成设计，不能直接在本仓库运行。试验时请使用一次性记忆库；复用文档 ID 可能替换原有内容。模型调用可能产生费用。可参考[已验证业务场景](/developer/business-scenarios)。
:::


这个历史方案介绍如何将 **Sanity CMS** 文章同步到 MemoraNexus，用于语义检索、时间查询和生成内容分析。

## 功能 {#features}

- **文章同步**: 自动将 Sanity 中的所有博客文章同步到 MemoraNexus
- **按文档 ID 更新**：使用 `document_id`；再次写入同一 ID 时可能替换原有内容
- **语义搜索**：使用自然语言查询查找相关内容
- **时间查询**：询问“我在 2025 一月写了什么？”
- **Reflect 用于洞察分析**：生成基于 AI 的博客内容分析
- **相关内容发现**：利用语义相似度启用“相关文章”功能

## 架构 {#architecture}

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│                 │         │                 │         │                 │
│   Sanity CMS    │───────▶│    Sync Script  │───────▶│   MemoraNexus     │
│   (Content)     │  GROQ   │   (TypeScript)  │  HTTP   │   (Memory)      │
│                 │         │                 │         │                 │
└─────────────────┘         └─────────────────┘         └─────────────────┘
                                                               │
                                                               ▼
                                                        ┌─────────────────┐
                                                        │                 │
                                                        │   Your App      │
                                                        │   - Recall      │
                                                        │   - Reflect     │
                                                        │                 │
                                                        └─────────────────┘
```

## 快速入门 {#quick-start}

### 1.启动 MemoraNexus {#1-start-memoranexus}

下面的 Docker 命令是未经验证的历史示例；端口映射可能对所有网卡开放，并复用宿主机数据目录。试验时请使用隔离的服务和数据目录，检查网络暴露及服务商实际费用。当前的 `./app.sh start` 启动方式请参见[安装指南](/developer/installation)。

选择您偏好的 LLM 提供商：

**选项 A：历史 Docker Compose 示例**

```bash
# Set your API key
export OPENAI_API_KEY=sk-...
# OR
export GOOGLE_API_KEY=...  # Gemini (free tier available)
# OR
export GROQ_API_KEY=...    # Groq (free tier available)

# Start MemoraNexus
docker compose up -d
```

**选项 B：直接使用 Docker**

```bash
export OPENAI_API_KEY=sk-...

# Requires a locally built memoranexus:local image; no public image is configured.
docker run --rm -it --pull never -p 8888:8888 -p 9999:9999 \
  -e MEMORANEXUS_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini \
  -v $HOME/.memoranexus-docker:/home/memoranexus/.pg0 \
  memoranexus:local
```

- **API**: http://localhost:8888
- **控制平面 UI**: http://localhost:9999

### 2.配置环境 {#2-configure-environment}

下面的历史命令可能覆盖已有 `.env`；复制前请检查并备份目标文件。

```bash
# Copy example config
cp .env.example .env

# Edit with your values
nano .env
```

所需设置：
```bash
# MemoraNexus
MEMORANEXUS_API_URL=http://localhost:8888
MEMORANEXUS_BANK_ID=blog-memory

# Sanity CMS
SANITY_PROJECT_ID=your-project-id
SANITY_DATASET=production
```

### 3.安装依赖项 {#3-install-dependencies}

```bash
npm install
```

### 4.同步您的博客文章 {#4-sync-your-blog-posts}

```bash
npm run sync
```

预期输出：
```
=======================================
  Sanity -> MemoraNexus Blog Sync
=======================================

Setting up memory bank...
Memory bank "blog-memory" ready

Fetching posts from Sanity CMS...
Found 10 posts to sync

Syncing posts to MemoraNexus...
  [1/10] "Why I Chose Qwik"... done
  [2/10] "Building AI Agents"... done
  ...

=======================================
  Sync Complete
=======================================
  Synced: 10 posts
```

### 5.查询您的内容 {#5-query-your-content}

```bash
npm run query
```

## 查询示例 {#query-examples}

### 语义搜索 {#semantic-search}

使用自然语言查找相关内容

```typescript
import { recallMemory } from './memoranexus-sdk.js';

// Find posts about AI agents
const result = await recallMemory('AI agents and automation', {
  budget: 'mid',
  maxTokens: 2048,
});

console.log(`Found ${result.results.length} relevant posts`);
```

### 时间查询 {#temporal-queries}

历史示例使用的适配器不在本仓库中，无法确认它是否转发该参数。即使它将 `queryTimestamp` 传给 Recall，此值也只是相对时间查询和排序的参考时间，并非严格日期过滤条件，也不保证返回全部匹配结果。

询问特定时间段的内容：

```typescript
// Posts from January 2025
const result = await recallMemory('What did I write about in January 2025?', {
  queryTimestamp: '2025-01-31T23:59:59Z',
});
```

### Reflect 洞察 {#reflect-for-insights}

生成基于 AI 的内容分析：

```typescript
import { reflectOnMemory } from './memoranexus-sdk.js';

// Analyze blog themes
const insights = await reflectOnMemory(
  'What are the main themes of my blog? What topics do I write about most?',
  { budget: 'high' }
);

console.log(insights.text);
```

### 相关内容发现 {#related-content-discovery}

为您的“相关文章”功能提供动力：

```typescript
// Find posts similar to a specific article
const related = await recallMemory(
  'Find posts related to "Why I Chose Qwik for My Personal Website"',
  { budget: 'mid' }
);
```

## 记忆结构 {#memory-structure}

每篇博客文章都存储了丰富的元数据，以实现最佳回忆：

```
# Blog Post: {title}

**Published:** {date}
**URL:** {base_url}/blog/{slug}
**Tags:** {tags}
**Reading Time:** {reading_time}

## Description
{description}

## Content
{full_content}
```

主要功能：
- **document_id**: `post:{slug}` \- 支持在重新同步时进行插入或更新
- **上下文**: `blog-post` \- 对记忆类型进行分类
- **时间戳**：文章发布日期，可用于时间查询

## 用例 {#use-cases}

### 1. AI 博客搜索 {#1-ai-powered-blog-search}

用语义理解替换关键词搜索：

```typescript
// Old: keyword matching
const results = posts.filter(p => p.title.includes('React'));

// New: semantic understanding
const result = await recallMemory('frontend framework tutorials');
```

### 2. 内容推荐引擎 {#2-content-recommendation-engine}

生成个性化推荐：

```typescript
const recommendations = await reflectOnMemory(
  'Based on a reader interested in "AI automation", recommend related posts'
);
```

### 3. 写作助手 {#3-writing-assistant}

根据您现有的内容获取主题建议：

```typescript
const suggestions = await reflectOnMemory(
  'What topics should I write about next? What gaps exist in my content?'
);
```

### 4. 内容分析 {#4-content-analytics}

分析您博客的演变：

```typescript
const analysis = await reflectOnMemory(
  'How have my writing topics evolved over the past year?'
);
```

## 配置 {#configuration}

### 环境变量 {#environment-variables}

| 变量 | 描述 | 默认值 |
|----------|-------------|---------|
| `MEMORANEXUS_API_URL` | MemoraNexus API 端点 | `http://localhost:8888` |
| `MEMORANEXUS_BANK_ID` | 记忆库标识符 | `blog-memory` |
| `SANITY_PROJECT_ID` | 您的 Sanity 项目 ID | （必填） |
| `SANITY_DATASET` | Sanity 数据集名称 | `production` |
| `SANITY_API_TOKEN` | Sanity API 令牌（用于私有数据集） | (无) |
| `SANITY_API_VERSION` | Sanity API 版本 | `2024-01-09` |
| `SITE_URL` | 博客基础 URL | `https://example.com` |

### 记忆库行为倾向 {#memory-bank-disposition}

该记忆库配置了针对博客内容优化的行为倾向：

```typescript
{
  skepticism: 2,   // Trusting - blog content is authoritative
  literalism: 4,   // Literal - exact content matters
  empathy: 3,      // Balanced
}
```

## 扩展到其他 CMS 平台 {#extending-for-other-cms-platforms}

此模式可适配任何 CMS。关键组件：

### 1.CMS 客户端 {#1-cms-client}

将 `sanity-client.ts` 替换为您的 CMS：

```typescript
// contentful-client.ts
import { createClient } from 'contentful';

export async function getAllPosts(): Promise<BlogPost[]> {
  const client = createClient({...});
  const entries = await client.getEntries({ content_type: 'blogPost' });
  return entries.items.map(transformPost);
}
```

### 2.内容转换 {#2-content-transformation}

确保您的内容已为语义搜索格式化：

```typescript
function formatPostContent(post: BlogPost): string {
  return `# ${post.title}
  
**Published:** ${post.date}
...
${post.content}`;
}
```

### 3.文档 ID 策略 {#3-document-id-strategy}

使用一致的文档 ID 以实现 upsert 行为：

```typescript
await retainBlogPost(content, {
  documentId: `post:${post.slug}`,  // Unique, stable identifier
  timestamp: post.date,
});
```

## 故障排除 {#troubleshooting}

### "连接被拒绝"错误 {#connection-refused-error}

确保 MemoraNexus 正在运行：
```bash
docker compose up -d
curl http://localhost:8888/health
```

### 同步期间出现“未找到帖子” {#no-posts-found-during-sync}

检查您的 Sanity 配置：
```bash
# Verify project ID
echo $SANITY_PROJECT_ID

# Test GROQ query
npx sanity query '*[_type == "post"][0..2]{title}'
```

### Recall/Reflect 响应缓慢 {#slow-recallreflect-responses}

耗时取决于向量模型、重排器、数据量和网络。较低的 `budget` 可能减少检索工作量，也可能影响召回质量；请结合实际业务测量。

## 资源 {#resources}

- [MemoraNexus 仓库](https://github.com/CalmBuilder/MemoraNexus)
- [MemoraNexus GitHub](https://github.com/CalmBuilder/MemoraNexus)
- [Sanity CMS 文档](https://www.sanity.io/docs)
- MemoraNexus 食谱（未配置分发源）

## 许可证 {#license}

MIT
