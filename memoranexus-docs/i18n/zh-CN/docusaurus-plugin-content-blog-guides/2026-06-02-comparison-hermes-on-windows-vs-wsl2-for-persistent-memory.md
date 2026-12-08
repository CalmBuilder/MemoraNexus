---
title: "Hermes 使用 Windows 还是 WSL2？"
authors: [benfrank241]
date: 2026-06-02T15:00:00Z
tags: [comparison, hermes, windows, memory]
description: "从安装环境、网络和工具链选择 Hermes 与 MemoraNexus 的接入方式。"
image: /img/guides/comparison-hermes-on-windows-vs-wsl2-for-persistent-memory.zh-CN.svg
hide_table_of_contents: true
---

![Hermes 使用 Windows 还是 WSL2 接入持久记忆](/img/guides/comparison-hermes-on-windows-vs-wsl2-for-persistent-memory.zh-CN.svg)

如果你在 Windows 电脑上使用 Hermes，可以考虑原生 Windows 和 WSL2 两种环境。二者都需要连接实际运行的 MemoraNexus 服务；要选哪一种，取决于你的 Hermes 版本和已有工具链。

:::note 验证范围
本项目验证过 MemoraNexus 的 MCP 工具，但尚未完成 Windows 原生 Hermes 或 WSL2 中 Hermes 的完整接入验收。本文是选择和排查指南，不能证明你的版本已经通过测试。
:::

<!-- truncate -->

> **快速选择**
>
> - 工作主要在 Windows、PowerShell 中进行时，可以先考虑原生 Windows，前提是所用 Hermes 版本和依赖支持。
> - 如果现有脚本、依赖和开发流程主要运行在 Linux，可考虑 WSL2。
> - 先确认 Hermes 能否访问 MemoraNexus 的实际地址和端口，再测试写入、召回与权限。

## 为什么有两种选择 {#why-the-choice-changed}

Hermes 官方文档列出了原生 Windows 与 WSL2 等安装方式；具体支持范围会随版本和安装方式变化，请以 [Hermes 官方安装说明](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/getting-started/installation.md) 为准。不要把 Hermes 的运行环境与 MemoraNexus 服务的位置混为一谈：它们可以位于不同机器或不同环境。

本项目的 `app.sh` 面向 Linux；发布的 Windows 命令行程序也不等于 Windows 上已启动完整服务。若服务运行在 Linux 或容器中，请先按实际部署启动并检查健康状态。

## 原生 Windows 适合什么情况 {#where-native-windows-wins}

如果项目文件、日常操作和其他依赖都在 Windows，可以先评估原生安装：

- 使用 PowerShell 和 Windows 文件路径。
- 少维护一套 Linux 环境。
- 与已有 Windows 工具协作。

能否安装和运行仍取决于 Hermes、Python 及其他依赖的具体版本。请先阅读其官方说明并做隔离测试。

## WSL2 适合什么情况 {#where-wsl2-still-wins}

如果主要使用 Bash 脚本、Linux 软件包或与服务器一致的开发环境，WSL2 可能更方便。注意 Windows 与 WSL2 有各自的文件路径、环境变量和进程；不要假定一边的配置和凭据会自动出现在另一边。

## 两种方式如何使用记忆 {#memory-behavior-is-mostly-the-same}

Hermes 最终通过配置的服务地址访问记忆库。无论运行在哪里，能否保留和找回记忆都取决于服务、数据库、插件或 MCP 配置及访问权限。

`127.0.0.1` 指向发起连接的环境；当服务在另一台机器或网络命名空间时，应填写实际可达的地址，不要把 `0.0.0.0` 当作客户端连接地址。还要确认防火墙、认证和服务端允许的访问范围。

## 实用建议 {#the-practical-recommendation}

先选择与你的现有工具最一致的环境，用独立测试库和虚构内容完成一次闭环。如果两边都能用，再根据脚本依赖、文件路径、升级和维护成本决定；无需把其中一种当成所有场景的默认答案。

## 正式使用前验证什么 {#what-to-test-before-you-commit}

1. 按所选 Hermes 版本的说明安装，并确认它可以正常启动。
2. 启动或复用自建 MemoraNexus，检查 API 和数据库状态，再确认 Hermes 所在环境能访问它。
3. 按[接入 Hermes Agent](/developer/hermes-agent-integration)配置 MCP 或记忆插件，使用新建的测试库。
4. 写入一条虚构信息，等待操作完成，再从新的会话召回并核对来源。使用 Reflect 前，还需配置可用模型并核对费用。
5. 分别验证权限、重启后的持久化和实际业务流程；结束后按团队的数据管理规则处理测试数据。

## 常见问题 {#common-mistakes}

- 把 Windows 和 WSL2 中的 `localhost`、路径或环境变量当作完全相同。
- 把 Windows CLI 当作已经启动的 API 和数据库。
- 只检查页面或接口能打开，就认定记忆已保存并能召回。
- 把记忆库 ID 当作权限隔离；实际访问仍需服务端认证和授权。

## FAQ {#faq}

### 现在可以选择原生 Windows 吗？ {#is-native-windows-good-enough-now}

可以根据 Hermes 官方支持情况尝试，但本项目尚未完成该环境的端到端验收。

### 还需要考虑 WSL2 吗？ {#should-developers-still-consider-wsl2}

如果现有依赖和脚本主要面向 Linux，WSL2 仍值得考虑。

### 两种环境都能使用持久记忆吗？ {#does-persistent-memory-work-in-both}

两者理论上都可以连接可达的 MemoraNexus 服务；是否可用需要分别完成连接、写入、召回和重启验证。

## 下一步 {#next-steps}

- 阅读[接入 Hermes Agent](/developer/hermes-agent-integration)，了解服务、MCP 与插件前提。
- 查看 [Hermes 集成说明](/sdks/integrations/hermes)，再选择合适的接入方式。
