import Figure from '@site/src/components/Figure';
import services from '@site/figures/services.json';

# 服务组成 {#services}

MemoraNexus 由三类服务组成，可根据部署需要一起运行或分别运行。

<Figure doc={services} />

## API 服务 {#api-service}

API 服务承载核心记忆引擎，处理以下操作：

- **写入（Retain）**：接收内容，提取事实并建立知识关系。
- **召回（Recall）**：从记忆中搜索相关内容。
- **反思（Reflect）**：结合记忆和配置生成回答。

```bash
memoranexus-api        # 默认端口：8888
```

API 服务本身不保存持久状态，可在负载均衡器后横向扩展；持久数据保存在 PostgreSQL 中。

默认情况下，API 也会在进程内处理后台任务，例如心智模型归纳。吞吐量较高时，可以关闭内置工作进程，改为运行独立工作进程。

## 工作进程服务 {#worker-service}

工作进程专门处理后台任务，与 API 使用**相同的软件包和 Docker 镜像**，但启动入口不同：

```bash
memoranexus-worker     # 默认指标端口：8889
```

工作进程通过 PostgreSQL 领取待处理任务，可以同时运行多个实例。

| 部署场景 | API 内置工作进程 | 独立工作进程 |
| --- | --- | --- |
| **开发** | 简单，适合一体运行 | 通常没有必要 |
| **小规模生产环境** | 所需基础设施较少 | 通常没有必要 |
| **高吞吐量** | API 可能成为瓶颈 | 可独立扩容 |
| **耗时任务** | 占用 API 侧资源 | 可隔离处理 |

使用独立工作进程时，关闭 API 内置工作进程，再启动一个或多个工作进程：

```bash
# 关闭 API 内置工作进程
MEMORANEXUS_API_WORKER_ENABLED=false memoranexus-api

# 启动独立工作进程
memoranexus-worker --worker-id worker-1
memoranexus-worker --worker-id worker-2
```

每个工作进程提供 `/health/live`（存活检查，不访问数据库）、`/health` 和 `/health/ready`（就绪检查，检查数据库），以及监控用的 `/metrics`。参见[监控：健康检查端点](./monitoring#health-endpoints)。

缩容或移除工作进程前，可使用 `memoranexus-admin decommission-worker <worker-id>` 释放其任务。

更多设置参见[配置：分布式工作进程](./configuration#distributed-workers)和[安装：分布式工作进程](./installation#distributed-workers)。

## 管理界面 {#control-plane}

管理界面用于查看和管理记忆库，可以：

- 浏览智能体和记忆库；
- 查看实体及其关系；
- 查看内容写入历史和操作；
- 交互式测试记忆召回。

管理界面连接 API，方便开发和排查问题。本项目尚未配置公开包仓库；本地运行可使用仓库根目录的 `./app.sh start`，其他部署方式参见[安装说明](./installation#control-plane)。
