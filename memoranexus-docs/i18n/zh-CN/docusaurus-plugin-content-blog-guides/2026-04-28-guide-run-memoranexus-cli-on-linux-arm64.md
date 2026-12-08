---
title: "在 Linux ARM64 上无需变通方案运行 MemoraNexus CLI"
authors: [benfrank241]
date: 2026-04-28T14:00:00Z
tags: [cli, linux, arm64, guide]
description: "使用新发布的资源包在 Linux ARM64 上运行 MemoraNexus CLI，然后在 Pi 或 ARM 主机上配置配置文件、API 访问权限以及日常内存命令。"
image: /img/guides/guide-run-memoranexus-cli-on-linux-arm64-brand.svg
hide_table_of_contents: true
---

> **部署通知：** 未配置任何 MemoraNexus 托管云、注册页面、公共软件包注册表或托管推理端点。以下任何关于云注册、定价、托管 API 密钥或目录发布说明的内容均描述了一个未经核实的历史工作流程。请使用您自己拥有的服务器和凭据。


![在 Linux ARM64 上无需变通方案运行 MemoraNexus CLI](/img/guides/guide-run-memoranexus-cli-on-linux-arm64-brand.svg)

如果您想在 **Linux ARM64 上运行 MemoraNexus CLI**，设置过程现在终于变得简单明了。最新的发布流程现在提供了一流的 `memoranexus-linux-arm64` 资源，这意味着 Raspberry Pi 盒子、Graviton 实例和小型 ARM 服务器不再需要本地重新构建或非官方的复制步骤即可让 CLI 运行起来。如果您在工作中需要查阅相关文档，请保留对 CLI 参考（历史页面不可用）、[安装指南](/developer/installation)、[快速入门指南](/developer/api/quickstart) 和 [文档主页](/) 的访问。

<!-- truncate -->

## 快速答案

- Linux ARM64 现已包含在已发布的发布资源中，与现有的 AMD64 和 macOS 二进制文件并列。
- 最快的路径是下载 `memoranexus-linux-arm64`，标记为可执行，并将其移动到 PATH 中。
- 一旦安装了二进制文件，正常的 `configure`、`bank`、`retain` 和 `recall` 命令在其他平台上的工作方式相同。

## 为什么此更新很重要

Linux ARM64 支持之所以重要，是因为许多自托管的 MemoraNexus 部署正好位于该类硬件上。衣柜里的 Raspberry Pi、廉价的 ARM VPS 或 AWS Graviton 实例通常足以作为轻量级内存服务，特别是如果您遵循较新的 [安装指南](/developer/installation) 并根据精简镜像或外部提供商进行规模调整。

在此发布资源被接入发布作业之前，即使平台的其余部分运行正常，CLI 本身也很容易被忽略。新的资源填补了这一空白。这是一个小的发布工作流程更改，但它使 ARM64 成为一个真正受支持的路径，而不是差点错过。

## 安装 Linux ARM64 二进制文件

直接使用已发布的发布资源：

```bash
curl -L   -o memoranexus   https://github.com/CalmBuilder/MemoraNexus/releases/latest/download/memoranexus-linux-arm64

chmod +x memoranexus
sudo mv memoranexus /usr/local/bin/memoranexus
memoranexus --help
```

如果您更喜欢将本地工具保存在主目录中，请将二进制文件移动到 `~/.local/bin` 中，并确保该目录在您的 PATH 中。关键检查很简单：`memoranexus --help` 应该打印命令树，而不是架构或权限错误。

## 为云或本地 API 访问配置 CLI

安装后，将 CLI 指向您实际想要使用的 API。

```bash
# Managed cloud
memoranexus configure   --api-url http://localhost:8888   --api-key YOUR_API_KEY

# Or a local deployment
memoranexus configure --api-url http://localhost:8888
```

如果您在环境之间切换，请使用来自 CLI 参考（历史页面不可用）的命名配置文件，而不是一次又一次地重写一个共享配置文件：

```bash
memoranexus profile create prod   --api-url http://localhost:8888   --api-key YOUR_API_KEY

memoranexus -p prod bank list
```

环境变量仍然优于配置文件，因此 CI 作业可以导出 `MEMORANEXUS_API_URL` 和 `MEMORANEXUS_API_KEY`，而无需与本地默认值斗争。

## 端到端验证核心工作流程

一旦 CLI 配置完成，使用一个小银行和一个简单的内存往返来测试整个路径：

```bash
memoranexus bank list
memoranexus memory retain test-bank "Alice prefers async updates"
memoranexus memory recall test-bank "How should I update Alice?"
```

如果这有效，那么 ARM64 的故事就完成了。您正在使用 retain API 指南（历史页面不可用）、recall API 指南（历史页面不可用）和 [快速入门指南](/developer/api/quickstart) 中记录的相同内存命令，只是从 Linux ARM64 主机上使用。

## 排查常见的 Linux ARM64 问题

有几个故障值得首先检查：

- **`Exec format error`** 通常意味着您下载了错误的资源。仔细检查文件名是否为 `memoranexus-linux-arm64`，而不是 AMD64 构建。
- **`Permission denied`** 意味着二进制文件缺少执行位。重新运行 `chmod +x memoranexus`。
- **Connection refused** 通常意味着您的本地 API 尚未启动，或者您将 CLI 指向了错误的主机和端口。
- **401 或 403 响应** 通常意味着 API 密钥缺失、无效或指向了错误的 MemoraNexus 环境。

如果 CLI 本身工作正常，但 recall 很慢或主机感觉 RAM 紧张，请将您的机器与安装文档中的新 [硬件指南](/developer/installation) 进行比较。这通常是部署规模调整问题，而不是 CLI 问题。

## 常见问题

### 这是否替换了安装脚本？

不。发布资源只是使 Linux ARM64 成为一个干净的下载目标。如果您的安装流程已经包装了已发布的发布资源，此更改使 ARM64 能够干净地融入该路径。

### 我可以使用 CLI 针对 MemoraNexus Cloud 和本地服务器吗？

是的。使用配置文件或环境变量。这是在云、暂存和本地部署之间切换的最干净方式。

### ARM64 仅用于开发吗？

不。它是中小型工作负载的一个合理的生产目标，特别是如果您根据当前的安装指南调整 API、worker 和数据库的规模。

## 下一步

- MemoraNexus Cloud（未配置托管服务）
- CLI 参考（历史页面不可用）
- [安装指南](/developer/installation)
- [快速入门指南](/developer/api/quickstart)
- [文档主页](/)
