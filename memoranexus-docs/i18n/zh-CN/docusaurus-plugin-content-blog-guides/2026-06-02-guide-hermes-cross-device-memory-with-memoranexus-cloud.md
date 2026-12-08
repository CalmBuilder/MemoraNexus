---
title: "让 Hermes 在多台设备间使用共享记忆"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [how-to, hermes, memory]
description: "让多台设备连接自己维护的记忆服务，并验证共享范围、认证和实际召回效果。"
image: /img/guides/guide-hermes-cross-device-memory-self-hosted-zh-CN.svg
hide_table_of_contents: true
---

![让 Hermes 在多台设备间使用共享记忆](/img/guides/guide-hermes-cross-device-memory-self-hosted-zh-CN.svg)

如果你在笔记本、工作站或服务器上分别运行 Hermes，各台设备的本地记忆不会自动合并。可以让获授权的客户端连接同一台自己维护的 MemoraNexus 服务，并使用预期的记忆库，再通过真实操作验证能否找回内容。

:::warning 验证范围
本项目目前没有配置 MemoraNexus 托管云。历史页面中的云注册和安装流程不适用于当前部署。本指南提供自建思路；真实 Windows、macOS 和远程 Hermes 对话尚未完成端到端验证。默认服务没有账户级认证；记忆库 ID 和标签不能代替身份认证或授权。
:::

<!-- truncate -->

> **先看要点**
>
> 1. 启动并保护自己管理的服务，确保每台设备能访问。
> 2. 参考 [Hermes 接入指南](/developer/hermes-agent-integration)，按客户端版本配置连接。
> 3. 只有确实应共享的数据才使用同一记忆库；由服务端验证访问权限。
> 4. 使用虚构数据，从设备 A 写入、检查操作完成后，再从设备 B 召回。
> 5. 不要将不同用户或客户的记忆仅靠不同库名视为完成安全隔离。

## 为什么本地记忆不能自动跨设备使用 {#why-local-memory-is-not-enough-across-devices}

一台设备上的本地文件或数据库不会自动同步到另一台设备。若需要共享，两个客户端必须能够访问同一持久化服务，并拥有目标库的访问权限；是否写入和召回成功还取决于插件、服务和实际操作结果。

## 步骤一：选择自己维护的服务 {#step-1-choose-memoranexus-cloud}

在支持的 Linux 环境中，可按项目说明从源码使用 `./app.sh start` 启动服务。首次生成的配置默认 `MEMORANEXUS_API_LLM_PROVIDER=none`：Retain 按文本分块保存，不自动抽取结构化事实；事实抽取和 Reflect 需要实际生效的模型配置，并可能产生费用。远程设备上的 `127.0.0.1` 指向的是远程设备自身，需填写它能够访问的真实服务地址。

默认服务没有账户级认证，监听 `0.0.0.0` 会允许网络可达的客户端连接。跨设备使用前，请由部署方配置并测试网络限制、传输加密、认证和授权；不要把未受保护的服务直接暴露到公网。具体接入步骤见 [Hermes 接入指南](/developer/hermes-agent-integration) 和 [Windows 与 Mac 跨设备指南](/guides/2026/06/02/guide-share-hermes-memory-across-windows-and-mac)。

## 步骤二：明确记忆库策略 {#step-2-make-your-bank-strategy-explicit}

可按经过认证的用户、项目或团队规划库 ID。需要共享的客户端应指向同一服务和预期的库，并由服务端分别授权；不同库名只决定路由，不会自动阻止其他客户端访问。

例如，为虚构项目选用 `project-demo`，并在每台设备核对实际选中的库。与项目无关的个人信息和其他客户的数据应按授权范围分开保存。

## 步骤三：验证跨设备接续 {#step-3-verify-the-flow-end-to-end}

1. 在设备 A 使用合成事实，调用已配置的写入功能。
2. 检查目标服务、库 ID 和异步操作结果，确认写入完成。
3. 在设备 B 连接同一服务与库，发起召回并核对返回内容。
4. 使用另一个没有访问权限的测试身份验证授权限制。

仅看到连接成功或插件状态正常，不能证明自动写入、自动召回和跨设备对话已经成功。真实验证可能调用已配置的模型并产生费用。

## 适用场景 {#best-use-cases-for-cross-device-memory}

### 个人助手 {#personal-assistant-workflows}

在获授权的设备间继续使用同一用户允许共享的偏好或背景信息。

### 编码工作 {#coding-workflows}

在两台工作站之间查找同一项目的约定和已确认决策；先检查两个客户端解析出的实际库 ID。

### 团队工作 {#team-operations}

在团队明确授权时，共享项目文档或公共决策；对成员身份、读写权限和数据保留分别设置规则。

## 哪些记忆不应共享？ {#when-not-to-share-a-bank}

不同客户、无权共享的项目、个人敏感信息和未经授权的资料应按实际权限边界处理。分库有助于组织数据，但仍需部署方执行并验证认证和授权。

## 常见错误 {#common-mistakes}

- 不同设备使用了不同的服务地址或库 ID。
- 把不同项目或客户的数据写入同一个库，却没有获得共享授权。
- 把相同库名、标签或网络连通误认为身份授权。
- 只检查 A 设备，没有在 B 设备核对实际召回与操作结果。

## 常见问题 {#faq}

### 笔记本和服务器能使用同一库吗？ {#can-i-share-one-bank-across-laptop-and-server}

可以按上述方式配置同一服务和库，但必须先配置权限，并在实际客户端上验证。

### 每台设备的 Hermes 安装路径必须相同吗？ {#do-i-need-the-same-local-hermes-install-path-on-every-machine}

不必相同。关键是各客户端能连接到获授权的同一服务和目标库，并正确触发写入与召回。

### 团队应当共享一个库吗？ {#should-teams-share-one-bank-too}

只有业务确实需要且相关人员获授权时才共享；个人或客户数据应按权限分开。

## 下一步 {#next-steps}

- [接入 Hermes Agent](/developer/hermes-agent-integration)
- [在 Windows 和 Mac 之间使用 Hermes 共享记忆](/guides/2026/06/02/guide-share-hermes-memory-across-windows-and-mac)
- 参考[将选定的本地记忆迁移到自建服务](/guides/2026/04/20/guide-move-hermes-memory-from-local-files-to-memoranexus-cloud)。[单库与多库比较](/guides/2026/04/16/comparison-single-bank-vs-multi-bank-memoranexus)是历史资料，使用前需重新核实内容和命令。
