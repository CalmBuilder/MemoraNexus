---
title: "在 MemoraNexus 列表视图中使用心智模型标签"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [mental-models, tags, control-plane, guide]
description: "了解心智模型列表、标签建议，以及标签如何影响刷新和认知反思。"
image: /img/guides/guide-use-mental-model-tags-in-memoranexus-list-view-brand.svg
hide_table_of_contents: true
---

> **部署说明：** 目前没有配置 MemoraNexus 托管云服务、注册页面、公共软件包仓库或托管模型接口。历史文章中涉及这些服务的操作未经当前部署验证，请使用自己管理的服务和凭据。

![在 MemoraNexus 列表视图中使用心智模型标签](/img/guides/guide-use-mental-model-tags-in-memoranexus-list-view-brand.svg)

心智模型是记忆库根据已有记忆整理出的长期认识。管理界面的列表视图可以帮助你查看模型的名称、查询和刷新状态，也可以用标签缩小列表范围。操作时可以参考[心智模型 API](/developer/api/mental-models)、[认知反思](/developer/api/reflect)、[观察结果](/developer/observations)和[文档首页](/)。

<!-- truncate -->

## 快速了解 {#the-quick-answer}

- 心智模型默认使用列表视图，也可以切换到仪表板视图。
- 标签建议来自心智模型实际使用的标签。
- 标签既影响模型刷新时使用的记忆，也可能影响 Reflect 能看到哪些模型。

## 列表视图有什么用 {#what-the-new-list-view-changes}

列表视图方便日常维护：一边查看多个模型的名称、源查询和刷新状态，一边查看选中模型的内容。如果需要，也可以切换到仪表板视图浏览。

## 使用标签建议筛选 {#filter-by-tags-with-real-suggestions}

筛选框会从当前记忆库的心智模型标签中提供建议，而不是使用普通记忆的全部标签。可以通过接口查看相同来源的标签：

```bash
curl "$BASE_URL/v1/default/banks/$BANK_ID/tags?source=mental_models"
```

请先将 `BASE_URL` 和 `BANK_ID` 设置为自己的服务地址和记忆库 ID；服务要求认证时，还需添加认证信息。

## 心智模型标签的作用 {#remember-what-mental-model-tags-actually-do}

心智模型的标签不只是列表上的分类。刷新模型时，标签会限制用来生成内容的记忆；[Reflect](/developer/api/reflect) 的标签筛选也会影响可见的心智模型。具体规则和可配置的匹配方式见[心智模型 API](/developer/api/mental-models)。

例如，为模型设置 `user:alice` 标签后，刷新会按相应的标签匹配规则选择记忆。如果相关记忆没有符合条件的标签，模型可能无法得到预期内容。标签筛选不是访问授权；多用户系统仍需在服务端做权限控制。

## 选择“任一”或“全部” {#use-any-vs-all-deliberately}

列表筛选支持两种常用方式：

- **任一**：用于浏览与所选标签相关的模型。
- **全部**：用于查找包含全部所选标签的模型。

如果结果比预期少，可以先检查筛选模式和模型本身的标签。API 中的 `any`、`all` 等模式对无标签内容还有不同处理；不要把它们理解为严格的安全隔离。

## 排查空白或不符合预期的结果 {#troubleshoot-empty-or-misleading-results}

- **模型存在但内容为空**：检查刷新状态，以及符合模型标签的记忆是否已经写入。
- **标签建议中没有目标标签**：检查是否有心智模型使用了该标签；普通记忆带有标签不代表模型也带有。
- **Reflect 的结果缺少某个模型**：检查请求的标签、匹配模式和模型标签，再查看[心智模型 API](/developer/api/mental-models)与[观察结果](/developer/observations)。

## 常见问题 {#faq}

### 仪表板视图还在吗？ {#is-the-dashboard-view-gone}

还在。列表和仪表板是两种可切换的查看方式。

### 为什么心智模型标签建议单独获取？ {#why-do-mental-model-tag-suggestions-need-a-separate-source}

普通记忆和心智模型使用的标签可能不同。单独查询心智模型标签，可以让筛选建议更贴近当前列表。

### 标签会让 Reflect 看不到某个心智模型吗？ {#can-a-tag-make-a-mental-model-disappear-from-reflect}

会。请求标签、模型标签和匹配模式共同决定结果；默认 `any` 模式也可能包含无标签模型，因此应根据实际模式检查，不能用标签代替授权。

## 下一步 {#next-steps}

- MemoraNexus 云服务尚未配置。
- [心智模型 API](/developer/api/mental-models)
- [认知反思](/developer/api/reflect)
- [观察结果](/developer/observations)
- [文档首页](/)
