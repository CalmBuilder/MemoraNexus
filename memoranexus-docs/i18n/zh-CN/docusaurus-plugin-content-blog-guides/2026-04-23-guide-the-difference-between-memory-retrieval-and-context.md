---
title: "记忆、检索和上下文有什么区别？"
authors: [benfrank241]
date: 2026-04-23T14:00:00Z
tags: [agents, memory, retrieval, guide]
description: "用通俗的例子理解智能体的记忆、检索和上下文，明确各自的职责。"
image: /img/guides/guide-the-difference-between-memory-retrieval-and-context-brand-zh-CN.svg
hide_table_of_contents: true
---

> **部署说明：** 本项目尚未配置 MemoraNexus 托管云、注册页面、公开软件包仓库或托管模型接口。请使用自己运行的服务和相应凭据。

![记忆、检索和上下文有什么区别？](/img/guides/guide-the-difference-between-memory-retrieval-and-context-brand-zh-CN.svg)

可以把记忆想成笔记本，把检索想成翻笔记，把上下文想成此刻摊在桌上、交给模型阅读的资料。三者相互配合，但不是同一件事。要查看具体接口，可参考[文档首页](/)、[快速开始](/developer/api/quickstart)、[Retain 写入接口](/developer/api/retain)和 [Recall 召回接口](/developer/api/recall)。

<!-- truncate -->

## 一句话说明 {#the-quick-answer}

- **记忆**：跨会话保存、以后可能有用的信息。
- **检索**：从已有信息中找到与当前问题相关的部分。
- **上下文**：本次调用模型时实际传给它的内容，例如指令、当前对话和召回结果。

## 为什么要区分它们？ {#why-this-matters-in-practice}

假设用户今天说“我吃素”。当前对话里有这句话，不代表新会话也能看到它：只有应用把它保存下来，未来才有机会再取回。即使记忆已保存，应用仍要在合适的时候检索，并把有用的结果放入模型上下文。

使用 MemoraNexus 时，可以通过 [Retain](/developer/api/retain) 写入信息，通过 [Recall](/developer/api/recall) 查找相关记忆。[Coding Agents 集成](/sdks/integrations/coding-agents)和 [OpenClaw 集成](/sdks/integrations/openclaw)展示了与智能体配合的不同方式。实际效果取决于写入、检索和上下文组装的配置，需在自己的环境中验证。

## 常见问题 {#what-usually-goes-wrong}

- 把当前提示词叫作记忆，却没有让信息持久保存。
- 只接了检索工具，却没有考虑记忆怎样产生、更新和管理。
- 无法解释一条召回结果从哪里来、为什么被放进上下文。

这些问题可能导致用户反复解释同一件事，也会增加排查成本。建议分别检查写入结果、召回结果和最终传给模型的上下文。

## 一个实用的记忆层需要做什么？ {#what-a-better-memory-layer-does-instead}

不必把所有内容都永久塞进提示词。更实用的设计是保存以后可能需要的信息，在需要时找回，再按上下文长度和相关性选择要交给模型的内容：

- 分清存储、检索和上下文组装的职责。
- 根据问题类型选择并调整检索策略。
- 控制传给模型的内容和 token 预算。
- 保留足够的记录，以便检查记忆如何进入上下文。

这些步骤各有配置和失败边界；不能仅凭一次正常回答就断定记忆已经成功写入。

## 哪些场景会遇到这些区别？ {#example-workflows-where-this-matters}

例如：

- 比较不同记忆方案时，区分数据是否真正持久保存。
- 为多个智能体设计共享或隔离的记忆范围。
- 排查模型为什么看到了不相关的信息，或没有看到需要的信息。

编码智能体的接入方法可参考 [Coding Agents](/sdks/integrations/coding-agents)，其他用法可参考[业务场景](/developer/business-scenarios)。记忆库名称和标签本身不是权限系统；多用户场景还需要服务端身份认证和授权。

## 如何在自己的系统里验证？ {#how-to-evaluate-this-in-your-own-stack}

1. 选一条今天学到、明天仍应记住的信息。
2. 决定它属于个人、项目还是需要授权后共享的范围。
3. 确认它已经写入预期的记忆库。
4. 在新的会话中提出相关问题，检查召回内容和实际交给模型的上下文。
5. 检查结果是否相关、是否过长，以及它有没有泄露给无权访问的人。

可以从[文档首页](/)和[快速开始](/developer/api/quickstart)开始，并在隔离测试环境中检查每一步。

## 常见问答 {#faq}

### 没有持久记忆，也能检索吗？ {#can-retrieval-exist-without-memory}

可以。例如，从一份静态文档集中搜索资料就是检索，即使这些资料不是由智能体在先前会话中写入的记忆。

### 存了记忆，不检索可以吗？ {#can-memory-exist-without-retrieval}

可以保存，但如果之后无法按需要找到并使用，对智能体的帮助就很有限。具体查找方式可以是搜索、按 ID 获取等，不一定只有一种检索算法。

### 为什么还要单独关注上下文？ {#why-does-context-deserve-separate-attention}

因为模型每次只能看到实际传入的内容。相关性、顺序和长度限制都会影响它能否有效使用这些资料。

## 下一步 {#next-steps}

- 在支持的 Linux 环境中，从项目根目录使用 `./app.sh start` 启动自己的服务。
- 阅读[文档首页](/)和[快速开始](/developer/api/quickstart)。
- 了解 [Retain 写入接口](/developer/api/retain)和 [Recall 召回接口](/developer/api/recall)。
