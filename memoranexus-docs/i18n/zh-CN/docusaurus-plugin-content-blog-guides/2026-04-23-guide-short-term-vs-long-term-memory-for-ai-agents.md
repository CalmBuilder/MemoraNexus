---
title: "AI 智能体的短期记忆与长期记忆"
authors: [benfrank241]
date: 2026-04-23T14:00:00Z
tags: [agents, memory, architecture, guide]
description: "了解 AI 智能体的短期记忆与长期记忆，包括每一层的作用，以及为什么有用的系统需要两者协同工作。"
image: /img/guides/guide-short-term-vs-long-term-memory-for-ai-agents-brand.svg
hide_table_of_contents: true
---

> **部署通知：** 未配置任何 MemoraNexus 托管云服务、注册页面、公共包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自行操作的服务器和凭据。


![AI 智能体的短期记忆与长期记忆](/img/guides/guide-short-term-vs-long-term-memory-for-ai-agents-brand.svg)

如果您正在尝试理解 **AI 智能体的短期记忆与长期记忆**，请从工作流程入手，而不是追逐流行语。短期上下文和长期记忆是合作伙伴，而非替代品。前者保持当前任务的一致性，后者在任务结束后保持有用知识的存活。如果您将这两层混为一谈，系统的可推理性会变差。清晰的分离使得保留、检索和提示设计更加可靠。如果您想了解这些想法背后的实现细节，请在阅读时随时参考 [文档主页](/)、[快速入门指南](/developer/api/quickstart)、[MemoraNexus 的 retain API](/developer/api/retain) 以及 [MemoraNexus 的 recall API](/developer/api/recall)。

<!-- truncate -->

## 简要回答

- 短期记忆是当前任务的活跃工作集。
- 长期记忆为未来的工作保留事实、偏好和先前的决策。
- 优秀的智能体系统有意地在这些层之间移动信息。


## 为什么这在实践中很重要

许多团队在拥有相关术语之前就已经注意到了这个问题。智能体在一次会话中显得能力出众，但在下一次会话中却出奇地脆弱。这通常意味着系统依赖于提示状态（prompt state）而不是持久化记忆。这也是为什么当您从演示转向生产工作流程时，临时上下文与持久记忆之间的区别如此重要。

实用的记忆设计为智能体提供了一种重用先前工作的方法，而无需将整个过去拖入每一个提示中。这正是构建者在希望存储持久信号时使用 [MemoraNexus 的 retain API](/developer/api/retain)，以及在希望系统稍后恢复正确上下文时使用 [MemoraNexus 的 recall API](/developer/api/recall) 的原因。同样的模式也出现在动手示例中，例如 [Claude Code 集成](/sdks/integrations/coding-agents)、[OpenClaw 集成](/sdks/integrations/openclaw) 以及 [使用 MemoraNexus 向 Codex 添加记忆](/sdks/integrations/coding-agents)。

## 常见错误

- 所有内容都保留在提示中，直到它被挤出窗口。
- 没有在适当的时候将内容提升为持久记忆。
- 由于无法区分活动上下文和存储上下文，系统召回了过多信息。


这些故障单独看似乎很小，但它们会叠加。一点遗忘会导致重复的上手培训。重复的上手培训会导致返工。返工最终会降低信任度，因为用户不再相信智能体能够向前传递重要的上下文。

## 更好的记忆层应该做什么

更好的设计是有选择性的。它并不试图永远保留每一个令牌。它专注于那些能改善未来工作的信号，并在它们发挥作用时使其可恢复。

良好的系统通常包括：

- 维护一个小而相关的活动上下文
- 将持久信号提升到长期存储中
- 仅在长期记忆支持当前任务时才检索它
- 保持这两层的可观察性和可调试性


这就是为什么架构比标签更重要。一个产品可以宣传其记忆功能，但仍然表现得像一个带有搜索功能的长提示。一个有用的系统必须能够很好地 retain，很好地检索，并将结果干净地适配回活动上下文中。

## 需要关注此问题的示例工作流程

您可以在以下工作流程中最清晰地看到其影响：

- 跨多个拉取请求工作的编码智能体
- 重新访问正在进行中的主题的研究助手
- 将账户历史记录带入新会话的支持系统


如果您想要跨工具共享记忆的实例，[AI 编码智能体的团队共享记忆](/sdks/integrations/coding-agents)（历史页面不可用）是一个很好的后续阅读材料。如果您想要代码驱动的示例，[Claude Code 持久记忆](/sdks/integrations/coding-agents)（历史页面不可用）和 [使用 MemoraNexus 向 Codex 添加记忆](/sdks/integrations/coding-agents) 展示了记忆如何改变日常开发工作流程，而不仅仅是理论。

## 如何在自己的技术栈中评估这一点

一个简单的评估框架效果很好：

1. 确定一件智能体今天学到、明天应该记住的事情。
2. 决定该信号属于个人、项目还是共享记忆。
3. 验证系统是否能够有意地 retain 它。
4. 测试它是否会在随后的正确工作流程中返回。
5. 检查召回的上下文是否足够简洁，以帮助而非分散注意力。

这也是 [文档主页](/) 和 [快速入门指南](/developer/api/quickstart) 重要的原因。当存储和 recall 模型清晰到足以检查时，良好的记忆系统更容易获得信任。

## 常见问题

### 聊天记录是短期记忆还是长期记忆？

通常是短期上下文，除非系统有选择地将其部分持久存储。

### 长期记忆可以替代提示上下文吗？

不可以。模型仍然需要当前任务的活跃工作集。

### 什么应该进入长期记忆？

偏好、持久事实、结果和决策都是很好的候选项。

## 下一步

- 如果您想要通往托管记忆后端的最快路径，请从 MemoraNexus Cloud 开始（托管服务未配置）
- 阅读 [文档主页](/)
- 跟随 [快速入门指南](/developer/api/quickstart)
- 回顾 [MemoraNexus 的 retain API](/developer/api/retain)
- 回顾 [MemoraNexus 的 recall API](/developer/api/recall)
- 探索 AI 编码智能体的团队共享记忆（历史页面不可用）
