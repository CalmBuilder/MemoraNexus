---
title: "Codex CLI 跨仓库记忆库规划"
authors: [benfrank241]
date: 2026-07-17
tags: [how-to, codex, bank-strategy, memory]
description: "按实际项目规划 Codex 记忆库，并了解同名仓库、共享记忆和访问授权的边界。"
image: /img/guides/guide-codex-memory-bank-strategy-across-repos-zh-CN.svg
hide_table_of_contents: true
---

> **部署说明：** 本项目尚未配置托管云、注册页面、公共软件包仓库或托管推理端点。请使用自己管理的服务和凭据。

![Codex CLI 跨仓库记忆库规划](/img/guides/guide-codex-memory-bank-strategy-across-repos-zh-CN.svg)

为不同代码仓库规划记忆库，可以减少其他项目的无关信息干扰。以下内容依据本仓库当前的 Coding Agents 集成源码整理；**自动安装、Codex 钩子和跨会话效果尚未完成端到端验证**。记忆库名称只是路由标识，不是认证或授权；请在服务端限制用户能访问的库，并使用合成数据与一次性测试库先验证。

先阅读 [Codex 集成文档](/sdks/integrations/codex)，核对当前客户端、服务和认证配置。旧版 [Codex 设置指南](/guides/2026/05/04/guide-codex-memory-with-memoranexus) 仅供参考，其中的安装方式和配置可能过时；另可参考 [文档主页](/) 与 [快速入门](/developer/api/quickstart)。

<!-- truncate -->

## 为什么编码记忆容易混乱 {#why-coding-memory-gets-messy-fast}

多个项目若共用一个库，某个仓库的测试习惯、缺陷记录或架构决定就可能出现在另一个仓库的召回结果中。按项目路由可以减少干扰，但应实际检查目标库，不能把库名当成安全边界。

## 按仓库规划记忆库 {#one-bank-per-repo}

当前 Coding Agents 源码中，如果当前路径没有命中映射、未设置固定 `bankId` 且没有显式关闭动态分库，默认使用 `coding-agent::{gitProject}` 模板。若显式设置 `dynamicBankId: false` 又未设置 `bankId`，会回退到固定库 `coding`。`{gitProject}` 一般取 Git 主工作区目录名；同一仓库的关联 worktree 默认共享该名称。不在 Git 仓库时，回退到会话开始目录的名称；无法可靠探测仓库时，钩子可能跳过该会话。

**同名的不同仓库可能得到相同库 ID。** 如需区分，先备份用户配置，再将实际绝对路径映射到不同库。下面只是 `~/.memoranexus/coding-agent.json` 的配置片段，应合并到已有配置，不能直接覆盖整个文件：

```json
{
  "mapPathToBank": {
    "/path/to/api-repo": "api-project",
    "/path/to/frontend-repo": "frontend-project"
  }
}
```

路径映射优先于固定库和动态库：先查当前目录；默认启用 worktree 解析时，未命中再查 Git 主工作区路径，显式设置 `resolveWorktrees: false` 则不做这一回退。每次查找中最长匹配前缀优先。具体路径和库 ID 需根据你的部署调整。同一仓库也可能被多个 Coding Agents 客户端使用，默认模板不按客户端名称区分。

## 适合保存哪些内容 {#what-to-retain}

适合长期查找的信息包括项目约定、容易出错的模块、已确认的问题根因和工程决策。写入前先确认数据授权，不要保存密钥或不应共享的信息。自动会话写入和事实提取受集成版本、配置、服务与模型影响，并不保证每次成功。

## 将 Codex 连接到 MemoraNexus {#connect-codex-to-memoranexus}

先按照 [Codex 集成文档](/sdks/integrations/codex) 选择自己管理的服务与连接方式，再检查钩子是否适用于你的 Codex 版本。项目未配置公共 npm 仓库；历史 [设置指南](/guides/2026/05/04/guide-codex-memory-with-memoranexus) 中的安装命令需要可信软件源，不能仅凭文档假定可用。安装前检查并备份现有 Codex 配置。

## 团队共享库 {#a-shared-bank-for-team-repos}

如果团队确实需要共享规范，可以在获授权的服务上使用固定库。下面是同一配置文件中的片段：

```json
{
  "bankId": "team-standards",
  "dynamicBankId": false
}
```

指向同一服务和库、且具有相应权限的客户端才能共享这些记忆。这个片段是将路由改到固定库，不会自动同时查询每个项目库和团队库；如需同时使用多库，必须由应用显式实现并验证。路径映射仍优先于固定库。

## 避免把所有项目混入一个库 {#avoid-one-all-purpose-bank}

如果不相关项目写入同一个库，召回结果可能混杂。项目知识和团队规范如何共享，应由数据授权和实际检索需求决定；切换库前先确认旧数据的位置与访问权限。

## 如何验证记忆 {#verify-that-memory-is-working}

1. 在两个隔离的测试仓库中分别记录不同的合成约定。
2. 检查实际使用的服务地址、库 ID、钩子日志和写入操作结果。
3. 结束并重新打开会话，分别在两个仓库请求各自的约定，核对服务端记录与返回内容。
4. 如果出现混淆，先检查两处是否使用了同一个库 ID 或路径映射；如果没有召回，检查钩子、模型、服务状态及权限。

不要只凭页面加载或安装成功判断记忆已生效。测试可能调用已配置的模型并产生费用。

## 常见错误 {#common-mistakes}

### 所有项目共用一个库 {#leaving-everything-on-one-bank}

先确认配置是否指定了固定 `bankId`，以及路径映射是否把不同项目指向同一个库。

### 团队规范只存在于某个项目库 {#putting-team-standards-in-a-per-repo-bank}

其他库不会自动看到这些内容；如需共享，先设计并授权共享方式。

### 以为不同仓库一定拥有不同库 {#expecting-one-repo-to-recall-anothers-context}

不同仓库可能同名，也可能被配置映射到同一个库；实际检查解析结果。库之间的数据路由与用户能否访问它们是两件事。

### 写入完成前就测试召回 {#testing-retain-before-a-session-ends}

钩子触发不等于写入完成。请先检查服务端操作状态；会话结束、异步处理或模型故障都可能影响结果。

## 常见问题 {#faq}

### 必须使用 MemoraNexus 云服务吗？ {#do-i-need-memoranexus-cloud}

不需要；本项目目前没有配置托管云。可以使用自己管理的服务，连接选项请结合 [设置指南](/guides/2026/05/04/guide-codex-memory-with-memoranexus) 和当前集成文档核实。

### 每个仓库一个库，还是共享一个库？ {#per-repo-banks-or-one-shared-bank}

项目私有信息通常按项目路由；只有获得授权且确有需要的内容才进入共享库。固定库与项目库不会因为此配置自动合并查询。

### 默认库怎样命名？ {#how-are-per-repo-banks-named}

当前源码默认模板为 `coding-agent::{gitProject}`，通常使用 Git 主工作区的目录名。不同仓库同名时可能冲突，可使用经核对的路径映射。

### 哪些内容不适合保存？ {#what-should-i-not-bother-retaining}

临时草稿、一次性命令、敏感密钥以及未经授权共享的数据通常不适合持久保存。按实际隐私和保留策略处理。

## 下一步 {#next-steps}

- 检查历史 [Codex 设置指南](/guides/2026/05/04/guide-codex-memory-with-memoranexus) 与当前版本的差异。
- 启动并保护自己管理的服务器。
- 阅读 [完整文档](/) 和 [快速入门](/developer/api/quickstart)。
- 查看 [召回 API](/developer/api/recall) 和 [写入 API](/developer/api/retain)。
- 阅读 [Codex 集成文档](/sdks/integrations/codex)。
