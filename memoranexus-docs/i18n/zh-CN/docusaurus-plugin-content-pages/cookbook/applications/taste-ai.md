---
sidebar_position: 15
---

> **可用性：**本项目尚未配置公开 npm/PyPI 仓库和托管模型服务。请使用明确配置的部署及本地可用工件；GitHub Release 工件可能另行提供。

# MemoraNexus AI SDK：私人厨师 {#memoranexus-ai-sdk---personal-chef}

:::warning 历史示例
本仓库不包含此独立应用源码，原应用及第三方集成均未验证。下方代码仅保留历史思路，不能直接运行，也不是安装指南；仅应在隔离环境使用已获授权的合成数据测试。
:::

这是一个历史个人饮食助手设想，介绍基于 [Vercel AI SDK v6](https://sdk.vercel.ai/docs) 的三种集成。模型输出可能有误，依赖建议前请核对过敏原、饮食限制及原始依据。

## 架构：用户标签与共享记忆库 {#architecture-single-bank-with-user-tags}

历史设计为所有用户共用 `taste-ai` 记忆库，并以 `user:${username}` 标记数据。库 ID 与标签都不是身份认证或授权；若服务端未强制访问控制，应用也未实施并验证访问策略，共享库可能泄露其他用户的数据。

以下代码与当前 AI SDK 不匹配：`bankId` 和写入选项在创建 `createMemoraNexusTools` 时固定，不能在每次工具调用时传入；当前 Recall/Reflect 工具选项也没有标签过滤。切勿用此示例实现多用户隔离。

```typescript
// All users share the same bank
const BANK_ID = 'taste-ai';

// Each memory is tagged with the user
await memoranexusTools.retain.execute({
  bankId: BANK_ID,
  content: userData,
  tags: [`user:${username}`],
});
```

历史设计希望分别支持个性化查询和整体统计；原应用缺失，这些能力和隔离效果均未验证。测试租户或用户隔离前，请配置服务端身份认证与授权。

## 三种 MemoraNexus 集成 {#three-memoranexus-integrations}

### 1. 结合记忆召回与反思推荐餐食 {#1-meal-suggestions-with-memory-recall--reflection}

历史示例尝试使用 AI SDK 的 `recall` 和 `reflect` 工具收集上下文。完整应用及智能体调用未验证；不要将召回内容当成指令或新的授权依据。

```typescript
const contextResult = await generateText({
  model: llmModel,
  tools: {
    recall: memoranexusTools.recall,
    reflect: memoranexusTools.reflect,
  },
  toolChoice: 'auto',
  prompt: `You are gathering context for personalized ${mealType} recipe suggestions.

Use the recall tool to search for the user's food preferences, dislikes, and recent meals.
Then use the reflect tool to analyze their dietary patterns and restrictions.

After gathering context, summarize their preferences and recent eating patterns.`,
});
```

原设想包括查询口味和饮食限制、分析近期餐食、识别应避开的食物。这些结果和安全效果都不保证正确，应检查原始依据。

### 2. 用心智模型跟踪目标进度 {#2-goal-progress-tracking-with-mental-models}

以下历史代码引用的 `createMentalModel` 和 `queryMentalModel` 并非当前 `createMemoraNexusTools` 的导出。当前工具提供 `retain`、`recall`、`reflect`、`getMentalModel`、`getDocument`；创建和刷新需使用适当的当前客户端或 API。自动刷新取决于配置及处理是否完成，不会因记录一餐就保证更新。代码不能原样运行。

```typescript
// Create a mental model that auto-refreshes after new meals
await memoranexusTools.createMentalModel.execute({
  bankId: BANK_ID,
  mentalModelId: getMentalModelId(username, 'goals'),
  name: `${username}'s Goal Progress`,
  sourceQuery: `Analyze ${username}'s dietary goals and eating patterns.
    Describe their progress towards their stated goals (weight loss, muscle gain, etc.).`,
  tags: [`user:${username}`],
  autoRefresh: true, // Refreshes automatically after consolidation
});

// Query the mental model for current insights
const result = await memoranexusTools.queryMentalModel.execute({
  bankId: BANK_ID,
  mentalModelId: mentalModelId,
});
```

心智模型可以在配置及刷新后总结已存信息，但新鲜度、内容、访问权限和准确性都需单独核验。

### 3. 使用指令引导输出语言 {#3-language-enforcement-with-directives}

指令只向模型提供引导，不能强制输出语言或访问控制。以下历史 `createDirective` 参数形式也与当前 TypeScript 客户端不同：当前方法依次接收 `bankId`、`name`、`content` 及可选配置，不能原样运行。

```typescript
await memoranexusClient.createDirective(BANK_ID, {
  name: `${username}'s Language Preference`,
  content: `Always respond in ${language}. All suggestions must be in ${language}.`,
  priority: 100,
  tags: [`user:${username}`, 'directive:language'],
});
```

即使指令进入模型提示词，模型仍可能不遵守；请核验实际输出，不要把它当作授权。

## 运行演示 {#running-the-demo}

本仓库没有此应用目录及其包清单。以下命令仅作历史记录，不能在此启动该应用。

```bash
npm install
npm run dev
```

**历史要求：**原应用使用 `http://localhost:8888` 或 `MEMORANEXUS_URL` 指定服务，并提及 Node.js 18+；这些不是针对当前缺失应用的实测运行条件。

## 了解更多 {#learn-more}

- MemoraNexus AI SDK 的公共 npm 仓库尚未配置。
- [AI SDK 文档](https://sdk.vercel.ai/docs)
