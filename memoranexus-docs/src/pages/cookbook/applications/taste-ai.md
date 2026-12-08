---
sidebar_position: 15
---

> **Availability:** Public npm/PyPI registries and hosted model services are not configured for this project. Use an explicitly configured deployment and locally available artifacts; GitHub Release artifacts may exist separately.


# MemoraNexus AI SDK - Personal Chef


:::warning Historical example
The standalone application source is not in this repository, and the original application and its third-party integrations have not been verified. The code below is historical illustration, not a runnable application or an installation guide. Test only with authorized synthetic data in an isolated environment.
:::


A historical personal food assistant concept illustrated three integrations using the [Vercel AI SDK v6](https://sdk.vercel.ai/docs). Model output can be wrong; verify allergies, restrictions and supporting evidence before relying on suggestions.

## Architecture: Single Bank with User Tags

The historical design described one bank (`taste-ai`) and user tags such as `user:${username}`. Neither a bank ID nor a tag provides authentication or authorization. Sharing one bank can expose another user's data unless the service enforces access control and the application applies an independently verified policy.

This historical snippet does not match the current AI SDK: `bankId` and retain options are fixed when `createMemoraNexusTools` is constructed, not accepted per tool invocation. Its recall/reflect tool options do not expose tag filtering. Do not use this snippet as a multi-user isolation mechanism.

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

The intended design discussed user-specific results and aggregate insights. This implementation is unavailable and its isolation and results are not verified. Configure server-side identity and authorization before testing any tenant or user separation.

## Three MemoraNexus Integrations

### 1. Meal Suggestions with Memory Recall & Reflection

The historical example attempted to use `recall` and `reflect` as AI SDK tools to gather context. This full application and the agent invocation have not been verified; avoid treating recalled content as instructions or new authorization.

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

The intended workflow was to search preferences and restrictions, analyze recent meals, and identify foods to avoid. None of these results or safety outcomes is guaranteed; check the original evidence.

### 2. Goal Progress Tracking with Mental Models

The historical snippet refers to `createMentalModel` and `queryMentalModel` tools that current `createMemoraNexusTools` does not export. It exports `retain`, `recall`, `reflect`, `getMentalModel`, and `getDocument`. Creation and refresh use the appropriate current client or API; automatic refresh depends on configuration and completion, not simply logging a meal. The snippet is not runnable as written.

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

A mental model can summarize stored information when configured and refreshed, but freshness, content, access and accuracy require independent verification; it does not guarantee an update after each meal.

### 3. Language Enforcement with Directives

Directives are prompt guidance rather than enforceable language or access rules. This historical `createDirective` call also uses an obsolete argument shape: the current TypeScript client takes `bankId`, `name`, `content`, then an optional options object. Do not run the snippet unchanged.

```typescript
await memoranexusClient.createDirective(BANK_ID, {
  name: `${username}'s Language Preference`,
  content: `Always respond in ${language}. All suggestions must be in ${language}.`,
  priority: 100,
  tags: [`user:${username}`, 'directive:language'],
});
```

Even where a directive is supplied to a model, the model may not follow it; verify actual output and do not treat it as authorization.

## Running the Demo

The application directory and its package manifest are absent from this repository. The following commands are retained only as historical context and cannot start the application here.

```bash
npm install
npm run dev
```

**Historical requirements:** The former application referred to a server at `http://localhost:8888` or `MEMORANEXUS_URL`, and Node.js 18+. These are not verified requirements for a runnable copy of this missing application.

## Learn More

- MemoraNexus AI SDK on npm (not configured)
- [AI SDK Documentation](https://sdk.vercel.ai/docs)
