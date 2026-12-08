---
title: "减少记忆整理时的内存压力"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [consolidation, memory, operations, guide]
description: "了解整理过程中的召回预算、源事实数量与 FlashRank 内存设置，并按实际工作负载测量。"
image: /img/guides/guide-reduce-memoranexus-consolidation-memory-fan-out-zh-CN.svg
hide_table_of_contents: true
---

> **部署说明：** 本项目尚未配置托管云、注册页面、公共软件包仓库或托管推理服务。请使用自己维护的服务和凭据。

![减少记忆整理时的内存压力](/img/guides/guide-reduce-memoranexus-consolidation-memory-fan-out-zh-CN.svg)

整理记忆时，系统可能先召回已有观察结果和相关源事实，再决定如何更新它们。较大的库或较高的候选数量可能增加内存和模型上下文开销。本页介绍当前源码中的几个相关默认值；实际效果仍需在自己的数据和配置上测量。相关说明包括 [配置指南](/developer/configuration)、[观察结果指南](/developer/observations)、[安装指南](/developer/installation) 和 [文档首页](/)。

<!-- truncate -->

## 快速答案 {#the-quick-answer}

- 当前源码中，整理过程的内部召回预算默认为 `low`。
- 当前源码默认对每条观察结果使用 256 token 的源事实预算；该值非负时不会使用另一个 4096 token 总预算。每条预算设为负数时会按单次内部 Recall 使用总预算，约定值为 `-1`。
- FlashRank 的 ONNX Runtime CPU 内存池默认关闭。当前整理内部 Recall 明确使用 `interleave`，不调用 FlashRank 交叉编码器；该选项影响实际使用 FlashRank 的其他路径，关闭它不保证进程内存下降。

## 为什么整理过程会占用更多内存 {#why-consolidation-used-to-fan-out}

一次整理可能涉及多条待处理记忆、内部召回、源事实和重排。当每一步取回的内容较多时，后续步骤需要处理的数据也可能增加。限制候选和上下文可以控制部分开销，但它们只是影响总体内存的因素之一。

## 首先使用新的受限默认值 {#use-the-new-bounded-defaults-first}

以下是当前源码中的相关默认值。若需要显式设置，可在确认部署方式和现有配置后使用：

```bash
export MEMORANEXUS_API_CONSOLIDATION_RECALL_BUDGET=low
export MEMORANEXUS_API_CONSOLIDATION_SOURCE_FACTS_MAX_TOKENS=4096
export MEMORANEXUS_API_CONSOLIDATION_SOURCE_FACTS_MAX_TOKENS_PER_OBSERVATION=256
export MEMORANEXUS_API_RERANKER_FLASHRANK_CPU_MEM_ARENA=false
```

默认每条预算为 256 时，4096 的总预算不会生效；每条预算设为负数时才使用总预算，约定值为 `-1`。该总预算针对单次内部 Recall，多个 Recall 合并后并不保证整个批次或模型上下文不超过 4096 token。整理内部 Recall 使用 `interleave`，不走 FlashRank；上面的 FlashRank 选项仅与其他实际使用该重排器的路径有关。

环境变量需要提供给实际运行的 API 或 worker 进程。修改前记录原值，按部署方式重启对应进程并确认生效；不要仅根据示例判断当前服务的配置。

## 仅当您有理由时才调整 {#tune-up-only-when-you-have-a-reason}

- 如果整理后的观察结果遗漏了重要事实，可评估提高内部召回预算或当前生效的每条／总源事实预算，并比较输出质量、耗时和费用。
- 如需调整并发或批量大小，请查阅 [配置指南](/developer/configuration) 中对应当前版本的选项及默认值。
- 一次只改一项，用相同数据规模和请求重新测量；保留修改前后的配置与结果。

## 检查其他部署因素 {#check-the-rest-of-the-deployment-shape-too}

进程常驻内存（RSS）还受嵌入模型、重排器、worker 数量、数据库和并发请求影响。检查这些组件是分开部署还是共用同一台机器，并确认本地与远程模型的资源占用。可结合 [安装指南](/developer/installation) 和 [服务指南](/developer/services) 排查。

## 一个简单的操作手册 {#a-simple-operating-playbook}

1. 记录实际配置和当前内存、耗时、调用费用。
2. 选择代表性的测试库，在整理期间观察峰值 RSS 和输出质量。
3. 修改一个参数并重新运行同一场景。
4. 对比结果，确认收益和质量变化，再决定是否保留。

## 常见问题 {#faq}

### 低召回预算会影响用户召回质量吗？ {#does-low-recall-budget-hurt-normal-user-recall-quality}

这里的变量直接控制整理过程中的内部召回，不直接设置用户调用 Recall 的预算。不过，整理结果发生变化后，后续查询可用的观察结果也可能不同，因此仍需验证真实业务效果。

### 为什么源事实预算默认为 4096 token？ {#why-cap-source-facts-at-4096-tokens}

4096 是总预算的配置默认值，但默认每条观察预算为 256，因而总预算默认并不生效。每条预算设为负数（约定值为 `-1`）时，它限制单次内部 Recall 选择的源事实；多次 Recall 合并后可以超过该值。实际设置应按模型上下文、数据规模和效果要求验证。

### 我应该重新打开 FlashRank CPU 内存池吗？ {#should-i-turn-the-flashrank-cpu-memory-arena-back-on}

只有实际路径使用该重排器时才需要考虑这一设置。当前整理内部 Recall 使用 `interleave`，不使用 FlashRank 交叉编码器；其他路径是否开启应根据目标环境实测决定。

## 后续步骤 {#next-steps}

- [配置指南](/developer/configuration)
- [观察结果指南](/developer/observations)
- [安装指南](/developer/installation)
- [文档首页](/)
