---
sidebar_position: 14
---

# Stance Tracker：立场跟踪示例 {#stance-tracker}

:::warning 历史示例
本仓库没有 Stance Tracker 独立应用源码。原应用、抓取流程和第三方集成都未验证，下方历史安装和部署片段不能在此启动该应用；仅应在隔离部署中使用已获授权的合成数据测试。
:::

历史设计希望结合 MemoraNexus 和网络搜索，跟踪候选人对议题的公开表态。此处没有可运行应用；提取出的表述、归属、时间及模型分析可能出错，应回查原始来源。

## 功能 {#features}

历史资料提出了按地区和候选人跟踪、时间分析、定期抓取、检测立场变化、时间线展示和来源链接。这些功能及来源准确性均未验证，不应把模型生成的变化视为事实。

## 架构 {#architecture}

### 记忆系统（MemoraNexus 集成） {#memory-system-memoranexus-integration}

历史设计描述了每个抓取智能体使用记忆库，通过 Retain 保存材料、Recall 检索、Reflect 分析，并结合时间查询。库 ID 不提供身份授权或用户隔离；需要独立配置并验证服务端访问控制。

### 技术栈 {#tech-stack}

原资料列出 Next.js、React、TypeScript、TailwindCSS、Recharts、Tavily、模型提供商和 node-cron。应用自身曾描述使用 JSON 文件存储；这不能替代 MemoraNexus 服务所需的数据库，本项目的 PostgreSQL 与 pgvector 配置仍需按部署确定。

## 前提条件 {#prerequisites}

历史设计需要可访问的 MemoraNexus API、Tavily 凭据和模型提供商凭据；第三方服务及应用未在此验证。

## 设置 {#setup}

除下方 MemoraNexus 服务启动命令外，这些命令均属于缺失应用的历史材料，不能在本仓库启动它。不要盲目复制：`cp .env.example .env` 可能覆盖已有配置；API 和模型调用可能产生费用。

### 1. 安装依赖 {#1-install-dependencies}

```bash
npm install
```

### 2. 配置环境 {#2-configure-environment}

历史资料先复制环境模板，再填写相应凭据：

```bash
cp .env.example .env
```

```env
# MemoraNexus API (from github.com/CalmBuilder/MemoraNexus)
MEMORANEXUS_API_URL=http://localhost:8888

# Tavily API (for web search)
TAVILY_API_KEY=your_tavily_api_key_here

# LLM Provider
LLM_PROVIDER=openai  # or anthropic, groq
LLM_API_KEY=your_llm_api_key_here
LLM_MODEL=gpt-4-turbo-preview
```

### 3. 启动 MemoraNexus {#3-start-memoranexus}

启动本仓库服务时，请将占位路径替换为实际项目根目录，然后运行现有启动器：

```bash
cd /path/to/memoranexus
./app.sh start
```

确认实际 API 地址及健康状态，例如该部署占用 8888 端口时可检查 `http://localhost:8888`。启动记忆引擎不会补齐缺失的 Stance Tracker 应用。

### 4. 运行应用 {#4-run-the-application}

这是原应用的历史命令，当前源码缺失，不能直接运行：

```bash
npm run dev
```

原资料使用 `http://localhost:3000`，不代表该端口当前属于此应用。

## 使用方法 {#usage}

以下是历史界面描述，未在本仓库验证；引用结果前须检查原始来源。

### 创建跟踪会话 {#creating-a-tracking-session}

历史界面依次设置地区、议题、候选人、时间范围及检查频率，然后开始跟踪。原资料要求填写国家，州或省及城市可选；检查频率列为每小时、每天或每周。这些历史选项未在本仓库验证。

### 查看结果 {#viewing-results}

原设计以时间线和标记展示候选人立场、置信度及可能的变化，并链接原始出处。置信度数值不保证结论准确；图表、变化与出处都需要独立核验。

### 管理会话 {#managing-sessions}

原设计包括暂停或继续、立即运行和查看状态；实际行为未验证。

## API 端点 {#api-endpoints}

以下是缺失应用自有的历史 API 设计，不是当前 MemoraNexus 服务端点。

### 会话 {#sessions}

- `POST /api/sessions`：创建会话。
- `GET /api/sessions?id={id}`：读取会话。
- `GET /api/sessions`：列出会话。
- `PATCH /api/sessions`：更新会话状态。

### 立场 {#stances}

- `POST /api/stances`：处理候选人立场。
- `GET /api/stances?sessionId={id}&candidate={name}`：读取立场。

### 调度器 {#scheduler}

- `POST /api/scheduler`：调度会话，动作包括 `start`、`stop`、`run`。

## MemoraNexus 集成示例 {#memoranexus-integration-examples}

下列代码是历史说明，应用客户端未提供，完整效果未验证；调用模型可能产生费用。

### 1. 保存记忆 {#1-storing-memories}

```typescript
// Store web scraping results
await memoranexusClient.retain(bankId, articleContent, {
  context: 'web_search_result',
  timestamp: articleDate,
  metadata: { url: articleUrl }
});
```

### 2. 语义搜索 {#2-semantic-search}

```typescript
// Search for relevant memories
const results = await memoranexusClient.recall(bankId, query, {
  budget: 'high',
  maxTokens: 8192
});
```

### 3. 时间过滤 {#3-temporal-filtering}

以下历史代码注释不准确：当前客户端的 `queryTimestamp` 是查询时间参考点，不是截至某天的硬过滤。即使使用 `temporal_window`，也只影响时间检索分支，并非对所有结果的最终排除规则；需要严格范围时，应选择合适的明确过滤并核对结果。

```typescript
// Query memories up to a specific point in time
const results = await memoranexusClient.recall(bankId, query, {
  queryTimestamp: '2024-12-01T00:00:00Z'
});
```

### 4. 上下文分析 {#4-contextual-analysis}

```typescript
// Generate analysis using stored memories
const response = await memoranexusClient.reflect(bankId,
  'What is the candidate\'s stance on this issue?',
  { budget: 'high' }
);
```

## 生产部署 {#production-deployment}

### Vercel 部署 {#vercel-deployment}

下方是缺失应用的历史部署草图，不是已验证方案。`vercel` 可能创建外部资源；没有实际应用、授权和审查过的部署方案时不要运行。

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Set environment variables in Vercel dashboard:
# - MEMORANEXUS_API_URL
# - TAVILY_API_KEY
# - LLM_PROVIDER
# - LLM_API_KEY
# - LLM_MODEL
```

历史资料提醒无服务器环境中的本地 JSON 文件可能不持久；若重建应用，应验证实际平台行为并选择合适的持久存储。

## 开发 {#development}

### 项目结构 {#project-structure}

以下目录树来自历史资料，不代表本仓库已有这些文件：

```
stancetracker/
├── app/
│   ├── api/          # API routes
│   ├── globals.css   # Global styles
│   ├── layout.tsx    # Root layout
│   └── page.tsx      # Main page
├── components/       # React components
├── lib/
│   ├── db/          # JSON database utilities
│   ├── memoranexus-sdk.ts    # MemoraNexus API client
│   ├── llm-client.ts       # LLM provider client
│   ├── web-scraper.ts      # Tavily web scraper
│   ├── scraper-agent.ts    # Content scraper
│   ├── rag-system.ts       # Memory retrieval
│   ├── stance-extractor.ts # Stance analysis
│   ├── stance-pipeline.ts  # Main pipeline
│   └── scheduler.ts        # Job scheduling
└── types/           # TypeScript types
```

### 增加大模型提供商 {#adding-new-llm-providers}

历史资料建议修改缺失应用的 `lib/llm-client.ts`；下方只是接口草图：

```typescript
private async newProviderComplete(messages, options) {
  // Implementation
}
```

## 限制 {#limitations}

历史资料提及搜索及模型服务的调用限制、来源核查、模型提取误差和 JSON 文件不适合高并发生产环境；这些仍需针对实际重建方案验证。

## 未来增强功能 {#future-enhancements}

历史规划包括社交媒体监控、音视频转录、多语言、情绪和比较分析、数据导出、变化通知及公共 API；本项目未验证这些功能。

## 许可证 {#license}

历史页面称缺失应用采用 MIT，但本仓库没有独立应用源码和许可证可供核实。

## 支持 {#support}

本仓库问题请参考 `github.com/CalmBuilder/MemoraNexus/README.md`；缺失应用本身不在本仓库。

Tavily 资料： https://tavily.com/
