---
title: "在 Windows 和 Mac 之间使用 Hermes 共享记忆"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, windows, mac, memory]
description: "了解如何让两台设备连接自己维护的 MemoraNexus，并验证是否能找回同一测试记忆。"
image: /img/guides/guide-share-hermes-memory-across-windows-and-mac-zh-CN.svg
hide_table_of_contents: true
---

![在 Windows 和 Mac 之间使用 Hermes 共享记忆](/img/guides/guide-share-hermes-memory-across-windows-and-mac-zh-CN.svg)

如果 Windows 工作站和 Mac 笔记本都连接到同一个记忆服务，并使用同一个获授权的记忆库，理论上可以在不同设备上找回同一份信息。本项目尚未配置 MemoraNexus 托管云，需要你自己运行服务。

<!-- truncate -->

:::warning 验证范围
本指南介绍跨设备配置思路，尚未完成真实 Windows 与 macOS 上 Hermes 对话的端到端验证。请先在每台设备的实际 Hermes 版本中分别测试连接和工具调用；模型调用可能产生费用。
:::

## 为什么需要共享服务？ {#why-this-matters}

两台机器各自保存的本地记忆不会自动合并。要测试跨设备使用，客户端需要访问同一个持久化服务和预期的记忆库，并且各自有权访问。相同库名只是路由信息，不是身份认证或授权。

## 第一步：连接同一个服务 {#step-1-put-both-installs-on-the-same-backend}

在支持的 Linux 环境中，可从 MemoraNexus 项目目录使用 `./app.sh start` 启动服务，再按[接入 Hermes Agent](/developer/hermes-agent-integration)分别配置两台设备。首次生成的配置默认 `LLM_PROVIDER=none`：写入可保存文本分块，依赖大模型的事实提取和 Reflect 需要配置可用模型；已有安装以实际配置为准，模型调用可能产生费用。

在远程设备上，`127.0.0.1` 指向的是那台设备自己，应填写它实际能够访问的服务地址。默认服务没有账户级认证，而监听 `0.0.0.0` 会允许网络中的客户端连接；跨设备使用前，请由部署方配置并验证网络访问、加密、身份认证和授权，不要直接将未保护的服务暴露到公网。

## 第二步：核对记忆库 {#step-2-keep-bank-naming-consistent}

为试验创建一个唯一的测试库，例如 `cross-device-test`，并在两端配置中使用相同 ID。完成验证后，再根据实际授权决定是否接入正式项目库。不要凭库名或标签推断用户已经被隔离；不同客户和不同权限范围需要服务端独立控制。

## 第三步：验证设备间接续 {#step-3-test-the-platform-handoff}

1. 在 Windows 端使用合成测试内容，通过已启用的工具尝试写入一段虚构测试文本。
2. 等待写入任务完成，并在管理界面确认目标库和保存的内容。
3. 在 Mac 端使用相同库，发起召回并检查结果和来源。
4. 交换两个方向再试，并检查无权访问的客户端是否被正确拒绝。

仅能连接 MCP 或看到插件状态，并不能证明自动保存、自动召回或跨设备对话已经成功。请以实际调用和结果为准。

## 适用场景 {#good-use-cases}

### 工作站与笔记本 {#workstation-plus-laptop}

在桌面处理项目，在笔记本继续查阅已获授权的项目记忆。

### 混合操作系统的团队 {#team-workflows-across-mixed-operating-systems}

团队成员可连接共享服务，但必须先确定各自的身份和可访问范围。

### 个人助手 {#personal-assistant-continuity}

在设备间延续个人偏好时，应确认保存内容和访问权限符合自己的预期。

## 什么内容应分开？ {#what-should-stay-separate}

不同客户、无关项目及个人与团队数据通常应分开规划。分库只是组织数据的一部分，还需要服务端认证与授权。

## 常见问题 {#common-mistakes}

- 两端填入不同服务地址或不同记忆库。
- 在远程机器上仍使用 `127.0.0.1`，误连到本机。
- 没有确认写入完成就立即判断召回失败。
- 将个人或敏感内容写入他人有权访问的共享库。

## 常见问答 {#faq}

### 两台设备的文件路径必须相同吗？ {#does-this-require-the-same-filesystem-layout-on-both-machines}

不一定；如果通过同一个远程服务访问同一个库，客户端的本地路径可以不同。实际接入仍需分别测试。

### 必须使用云服务吗？ {#is-cloud-required}

不需要购买托管云；两端需要能安全访问同一个你维护的服务。本项目目前没有配置托管云。

### 团队可以共享项目记忆吗？ {#can-this-work-for-team-shared-repo-memory-too}

可以设计为共享，但必须先落实身份认证、授权和数据范围，并验证各客户端的实际行为。

## 下一步 {#next-steps}

- 阅读[接入 Hermes Agent](/developer/hermes-agent-integration)和 [Hermes 集成说明](/sdks/integrations/hermes)。
- 查看[业务场景与使用示例](/developer/business-scenarios)。
- 旧的[云服务文章](/guides/2026/06/02/guide-hermes-cross-device-memory-with-memoranexus-cloud)仅供历史参考，不代表本项目提供托管云。
