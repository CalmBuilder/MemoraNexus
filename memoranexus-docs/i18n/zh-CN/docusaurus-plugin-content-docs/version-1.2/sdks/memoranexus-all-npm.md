---
sidebar_position: 6
---

> **软件包来源：** [GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 已提供 Python 和 CLI 工件。本项目尚未配置可信的公共 npm 或 PyPI 仓库；本页的包管理器命令需要使用自行配置的可信索引，或本地构建的软件包及其依赖，不会自动获取 GitHub Release 工件。受支持的 Linux 系统可在源码目录执行 `./app.sh start`；各项集成需分别验证。

> **历史版本说明：** 本页保留旧版本的功能描述，不能保证适用于当前版本。下方选项和示例已对照当前仓库核查，历史发布版本可能行为不同；运行前请确认已安装的软件包版本和部署配置。

# Node.js 编程接口 {#programmatic-api-nodejs}

`@memoranexus/all` 用于从 Node.js 代码启动和管理本机 MemoraNexus 守护进程，与 Python 的 [`memoranexus-all`](./memoranexus-all.md) 用途相近。它负责服务生命周期；记忆写入和查询需配合 [`memoranexus-sdk`](./nodejs.mdx)。

守护进程作为独立的操作系统进程运行，默认通过 `127.0.0.1` 与它通信，并不运行在 Node.js 进程内部。本包**不包含 HTTP 客户端**；启动后使用 [`memoranexus-sdk`](./nodejs.mdx) 中的 `MemoraNexusClient` 连接 `server.getBaseUrl()`。

## 工作方式 {#how-it-works}

1. `server.start()` 确定 `memoranexus-embed` 命令：设置 `embedPackagePath` 时使用 `uv run --directory <path>`；明确设置 `embedVersion` 时使用 `uvx`；否则尝试同级源码目录，没有可用源码或版本则报错。
2. 执行 `profile create <name> --merge --port <port> [--env KEY=VALUE ...]`，将 `options.env` 中的值作为 `--env` 参数传入。
3. 执行 `daemon --profile <name> start`。
4. 轮询 `http://host:port/health`，直到返回成功的 2xx 状态或超过 `readyTimeoutMs`。
5. `server.stop()` 执行 `daemon --profile <name> stop`。

可以通过 `env`、`extraProfileCreateArgs`、`extraDaemonStartArgs` 传递守护进程设置。`env` 中的值会作为 `--env` 命令参数传递并写入 Profile 配置；凭据可能被本机进程查看者看到，也会保留在 Profile 文件中，请保护本机账号和配置文件。

## 环境要求 {#requirements}

- **Node.js 22 或更新版本**，使用全局 `fetch` 和 `AbortSignal.timeout`。
- `PATH` 中可用的 **`uv` / `uvx`**：本地源码使用 `uv`，明确选择已发布版本时使用 `uvx`。安装方法见 [uv 文档](https://docs.astral.sh/uv/)。

## 安装 {#install}

```bash
npm install @memoranexus/all memoranexus-sdk
```

## 示例 {#example}

示例使用随机 Profile 和记忆库 ID，并探测本机空闲端口，以减少覆盖或停止已有服务的风险。端口探测结束后不会持续占用该端口，若启动前被其他进程抢占，应重新选择端口。请先配置 LLM 服务商及其所需凭据；Retain 可能产生模型调用费用。

```ts
import { createServer } from 'node:net';
import { randomUUID } from 'node:crypto';
import { MemoraNexusServer, consoleLogger } from '@memoranexus/all';
import { MemoraNexusClient } from 'memoranexus-sdk';

// Probe a free local port; another process may claim it before startup.
const probe = createServer();
await new Promise<void>((resolve, reject) => {
  probe.once('error', reject);
  probe.listen(0, '127.0.0.1', resolve);
});
const address = probe.address();
if (!address || typeof address === 'string') throw new Error('No local port available');
const port = address.port;
await new Promise<void>((resolve, reject) => probe.close(error => error ? reject(error) : resolve()));

const exampleId = `example-${randomUUID()}`;
const server = new MemoraNexusServer({
  profile: exampleId,
  port,
  embedPackagePath: process.env.MN_EMBED_CHECKOUT,
  env: {
    MEMORANEXUS_API_LLM_PROVIDER: process.env.MEMORANEXUS_API_LLM_PROVIDER,
    MEMORANEXUS_API_LLM_API_KEY: process.env.MEMORANEXUS_API_LLM_API_KEY,
    MEMORANEXUS_API_LLM_MODEL: process.env.MEMORANEXUS_API_LLM_MODEL,
    MEMORANEXUS_API_LLM_BASE_URL: process.env.MEMORANEXUS_API_LLM_BASE_URL,
  },
  logger: consoleLogger,
});

try {
  await server.start();
  const client = new MemoraNexusClient({ baseUrl: server.getBaseUrl() });
  await client.retain(exampleId, 'Alice prefers dark mode.');
  const recall = await client.recall(exampleId, 'What are Alice’s preferences?');
  console.log(recall.results);
  // Optional: delete only this example bank after inspecting the result.
  // await client.deleteBank(exampleId);
} finally {
  // Stops the uniquely named example profile, not an existing profile.
  await server.stop();
}
```

如果服务已经在其他位置运行，无需启动本地守护进程，直接让 `MemoraNexusClient` 指向远程服务地址即可。

## `MemoraNexusServerOptions` {#memoranexusserveroptions}

| 选项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `profile` | `string` | `"default"` | 各子命令使用的 Profile 名称。 |
| `port` | `number` | `8888` | 守护进程使用的 TCP 端口。 |
| `host` | `string` | `"127.0.0.1"` | 健康检查和客户端 URL 使用的地址；单独设置此项不会修改守护进程的监听地址。 |
| `embedVersion` | `string` | 未设置 | 明确指定通过 `uvx` 运行的已发布 `memoranexus-embed` 版本；未指定时使用本地源码。 |
| `embedPackagePath` | `string` | — | 本地源码目录，优先于 `embedVersion`；使用 `uv run --directory`。 |
| `env` | `Record<string, string \| undefined>` | `{}` | 传给进程并通过 `--env KEY=VALUE` 写入 Profile 的环境变量。可用来设置 `MEMORANEXUS_API_*` 或 `MEMORANEXUS_EMBED_*`。 |
| `extraProfileCreateArgs` | `string[]` | `[]` | 原样追加到 `profile create` 的参数。 |
| `extraDaemonStartArgs` | `string[]` | `[]` | 原样追加到 `daemon start` 的参数。 |
| `platformCpuWorkaround` | `boolean` | macOS 上为 `true` | 自动设置 `MEMORANEXUS_API_EMBEDDINGS_LOCAL_FORCE_CPU=1` 和 `MEMORANEXUS_API_RERANKER_LOCAL_FORCE_CPU=1`，避免 Metal／MPS 崩溃；调用方的 `env` 值优先。 |
| `readyTimeoutMs` | `number` | `30000` | 等待 `/health` 成功响应的最长时间，单位毫秒。 |
| `readyPollIntervalMs` | `number` | `1000` | 等待就绪期间的轮询间隔，单位毫秒。 |
| `logger` | `Logger` | 不输出 | 可注入的 `debug`／`info`／`warn`／`error` 日志对象；包中提供 `consoleLogger` 和 `silentLogger`。 |

## 服务方法 {#server-methods}

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| `start()` | `Promise<void>` | 配置 Profile、启动守护进程并等待健康检查。重复调用可复用已有配置，但同名 Profile 会被合并修改。 |
| `stop()` | `Promise<void>` | 停止该 Profile 对应的守护进程；失败时记录日志并返回，不抛出异常。 |
| `checkHealth()` | `Promise<boolean>` | 执行一次 `/health` 探测，超时为 2 秒。 |
| `getBaseUrl()` | `string` | 获取客户端连接用 URL，可直接传给 `MemoraNexusClient`。 |
| `getProfile()` | `string` | 获取该实例使用的 Profile 名称。 |

Retain、Recall、Reflect 和记忆库管理等操作请使用 [`memoranexus-sdk`](./nodejs.mdx)。
