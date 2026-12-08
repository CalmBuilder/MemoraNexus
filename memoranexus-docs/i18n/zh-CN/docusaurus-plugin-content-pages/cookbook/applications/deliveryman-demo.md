---
sidebar_position: 7
---

# 配送智能体示例 {#deliveryman-demo}

:::warning 历史示例
本页介绍一个历史演示方案。其前后端源码未包含在本仓库，也没有配置发布地址，因此目前不能根据本页启动该演示。下文是场景说明，并非本版本已验证的运行结果。
:::

这个方案设想让配送智能体在办公楼之间送包裹，并利用 MemoraNexus 找回之前记住的员工位置和路线。

## 前提条件 {#prerequisites}

历史演示使用 Python 3.11 及以上、Node.js 18 及以上，以及 Python 包管理器 [uv](https://docs.astral.sh/uv/)。演示源码尚未提供，这些条件本身不能让演示运行。

## 配置（新环境） {#setup-fresh-environment}

### 1. 克隆仓库 {#1-clone-repositories}

目前已配置的只有 MemoraNexus 引擎仓库：

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git
cd MemoraNexus
```

独立演示的源码仓库尚未配置。

### 2. 启动 MemoraNexus API {#2-start-memoranexus-api}

在已完成配置的源码目录执行：

```bash
./app.sh start
```

### 3. 启动管理界面（可选） {#3-start-memoranexus-control-plane-optional}

同一脚本会启动管理界面；可以用 `./app.sh status` 查看服务状态。

### 4. 启动演示后端 {#4-start-demo-backend}

此仓库目前没有提供历史演示后端。

### 5. 启动演示前端 {#5-start-demo-frontend}

此仓库目前没有提供历史演示前端。

### 6. 打开演示 {#6-open-the-demo}

启动 MemoraNexus 引擎本身不会启动该历史演示。

## 工作方式 {#how-it-works}

历史方案描述的流程如下：

1. 智能体接收配送任务。
2. 它在楼层、电梯和楼宇之间移动，途中获知员工位置。
3. 完成任务后，应用通过 Retain 写入相关信息。
4. 后续任务可以通过 Recall 找回相关记忆；心智模型需要根据需求配置和验证。

这些步骤用于说明一种接入方式，并不保证记忆提取、路线学习或任务成功。

## 架构 {#architecture}

历史设计中，浏览器连接演示前端，前端通过 WebSocket 连接演示后端，后端再通过 HTTP 调用 MemoraNexus API。演示前后端当前未随项目分发。

```text
Browser (5173) → Frontend (React + Phaser)
                    ↓ WebSocket
                 Backend (8000) → FastAPI + Delivery Agent
                    ↓ HTTP
                 MemoraNexus API (8888) → Memory Engine + PostgreSQL
```

## 常见问题 {#troubleshooting}

由于演示前后端尚未提供，其原有排错步骤不适用于当前仓库。排查记忆引擎时，可以查看 `./app.sh status` 和[配置参考](/developer/configuration)。
