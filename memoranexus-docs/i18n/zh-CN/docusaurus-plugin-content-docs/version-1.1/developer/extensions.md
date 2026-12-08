> **包可用性：** 带有 MemoraNexus 品牌标识的包目前尚未发布。本页面上的包管理器安装命令仅为历史示例，在配置了受信任的版本之前，请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 扩展 (Extensions)

扩展允许您在不修改核心代码的情况下自定义和扩展 MemoraNexus 的行为。它们支持多租户、自定义身份验证、额外的 HTTP 端点以及操作钩子。

---

## 可用扩展

### TenantExtension

处理多租户和 API 密钥身份验证。验证传入的请求并确定对数据库操作使用哪个 PostgreSQL 模式，从而在数据库级别实现租户隔离。

**内置：ApiKeyTenantExtension**

一种简单的实现，用于根据环境变量验证 API 密钥，并为所有经过身份验证的请求使用 `public` 模式。

```bash
MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_api.extensions.builtin.tenant:ApiKeyTenantExtension
MEMORANEXUS_API_TENANT_API_KEY=your-secret-key
```

**不再内置：SupabaseTenantExtension**

验证 [Supabase](https://supabase.com) JWT，并为每个经过身份验证的用户提供独立的 PostgreSQL 模式。它现在位于 [扩展注册表](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/supabase-tenant) 中，该注册表记录了其配置并提供了一个 Dockerfile，用于构建包含它的镜像。

:::warning 0.9.3 中的破坏性变更
直到 0.9.2 版本，此扩展都是内置的，位于 `memoranexus_api.extensions.builtin.supabase_tenant`。该路径已不存在，因此仍指向它的安装会在启动时因 `ModuleNotFoundError` 而失败。将扩展添加到您的镜像并设置 `MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_supabase_tenant:SupabaseTenantExtension`。所有 `MEMORANEXUS_API_TENANT_*` 设置和模式命名保持不变。
:::

**外部：StaticKeysTenantExtension**

一种完全自托管的多用户模式：用户及其 API 密钥在环境变量中声明（无需外部身份提供商，无需用户表）。每个用户映射到他们自己的 PostgreSQL 模式（`{prefix}_{user_id}`），在首次访问时按需配置，从而在用户之间实现数据库级别的内存隔离。多个 API 密钥可以映射到同一个用户和模式。

用户 ID 不区分大小写：它们在构建模式名称之前会被转换为小写（并将连字符规范化为下划线），因此 `Rafael`、`rafael` 和 `RAFAEL` 都会解析到相同的租户模式。

它位于 [扩展注册表](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/static-keys-tenant) 中，该注册表记录了其配置并提供了一个 Dockerfile，用于构建包含它的镜像。

对于其他具有每个租户独立模式的 multi-tenant 设置（例如基于自定义 JWT 的身份验证），请实现自定义 `TenantExtension`。

---

### HttpExtension

在 `/ext/` 路径前缀下添加自定义 HTTP 端点。适用于添加与 MemoraNexus 内存引擎集成的特定领域 API。

提供两种路由器方法：
- `get_router(memory)` — 返回挂载在 `/ext/` 的 FastAPI 路由器
- `get_root_router(memory)` — 返回挂载在应用程序根目录的 FastAPI 路由器（用于已知端点或必须位于特定位置的其他路径）。默认返回 `None`。

**无内置实现** - 实现您自己的以添加自定义端点。

```bash
MEMORANEXUS_API_HTTP_EXTENSION=mypackage.ext:MyHttpExtension
```

---

### OperationValidatorExtension

挂钩到 retain/recall/reflect 操作以进行验证和监控。用例包括：
- 速率限制和配额强制执行
- 权限检查和内容过滤
- 审计日志和使用跟踪
- 自定义指标收集

**无内置实现** - 根据您的要求实现您自己的。

`self.context` 是进程范围的扩展上下文 — 用于进程全局句柄，如 `get_memory_engine()`。它不包含每请求状态：从每个钩子的参数中获取租户和银行（`ctx.bank_id` 和 `ctx.request_context`，后者持有由租户扩展解析的身份）。

```bash
MEMORANEXUS_API_OPERATION_VALIDATOR_EXTENSION=mypackage.validators:MyValidator
```

---

### MCPExtension

在 MemoraNexus MCP 服务器上注册额外的 MCP（模型上下文协议）工具。使外部包能够添加自定义工具，而无需修改核心代码。

**无内置实现** - 实现您自己的以添加自定义 MCP 工具。

```bash
MEMORANEXUS_API_MCP_EXTENSION=mypackage.mcp:MyMCPExtension
```

---

### LLMRequestExtension

决定每次 LLM 调用去向哪个 LLM 以及使用哪些凭据。使用它可以：

- **按客户计费。** 通过网关（LiteLLM 代理、Bifrost、OpenRouter、Portkey 等）预付 LLM 支出，该网关为每个客户提供虚拟密钥，并使用其客户的密钥发送每个银行的调用。
- **按银行或操作选择模型。** 一个银行的 retain 使用廉价模型，另一个银行的 reflect 使用强模型，每个客户使用不同的提供商或云账户。

它在 API 进程和 worker 中，针对每次 LLM 调用被询问一次，参数包括租户模式、银行和操作（retain、reflect、合并、心智模型刷新）。它回答一个 `LLMRequestOverrides`，或者返回 `None` 以使用服务器自身的 LLM。抛出异常则拒绝该调用。

```bash
MEMORANEXUS_API_LLM_REQUEST_EXTENSION=mypackage.llms:MyLLMs
```

答案可以携带：

| 字段 | 效果 |
| --- | --- |
| `llm` | 将调用发送到此 LLM 而不是服务器的：提供商、模型、基础 URL、密钥以及其他每个 LLM 的设置（`LLMMemberConfig`，多 LLM 链成员的形状）。未设置的字段继承服务器的全局 LLM 默认值，除了其凭据（默认标头、Vertex 服务账号、Codex 主目录、LiteLLM 路由器配置）；超时和重试继承操作的设置。 |
| `api_key` | 调用所去的 LLM 的密钥（服务器的，或 `llm` 的 — 它填充一个自身没有密钥的 `llm`）。 |
| `headers` | 额外的请求标头，例如网关的客户 ID。 |

注意事项：

- **选择是服务器端的。** 没有任何内容来自 API 调用者。如果您的扩展根据调用者可编写的内容（银行配置、元数据）构建答案，请对其进行验证 — 否则这就是端点或密钥来自用户输入的地方。
- **不带 `llm` 的凭据不会产生新的客户端开销。** 密钥和标头附加到现有 SDK 客户端的每次调用副本上，该副本共享其连接池。支持 OpenAI 兼容端点（`openai`、`groq`、`deepseek`、`openrouter`、`fireworks`、`lmstudio`、任何设置为 `base_url` 的网关...）、`anthropic` 和 `litellm` 路由到带密钥的后端（OpenAI、Anthropic、Azure、Gemini AI Studio、OpenRouter、LiteLLM 代理...）。如果答案给定了密钥或标头，则**拒绝**对任何其他提供商（`gemini`、`vertexai`、`ollama`、`bedrock`、`litellmrouter`、OAuth/CLI 提供商）的调用，绝不会在配置的凭据上发送。要更改其中一个的密钥，请回答一个完整的 `llm`。当服务器的默认标头携带凭据（`Authorization`、`x-api-key`、`x-portkey-api-key`...）且答案未覆盖时，也会拒绝密钥，因为 SDK 会发送那个凭据。
- **链中的每个 LLM 询问一次。** 使用多 LLM 链或每个操作一个提供商时，每个 LLM 分别询问；在分发密钥之前检查 `target.provider`。
- **Reflect 提示缓存处于关闭状态** 当安装此扩展时：Gemini 的分步 reflect 缓存在服务器的 LLM 上创建，不在扩展决定的调用之外。
- **`llm` 答案构建一次并重复使用**，每个进程最多 64 个不同的 LLM（最近最少使用的会被丢弃）。在一个大型用户群上为每个用户回答一个 LLM 的扩展应使用网关和 `api_key`。
- **无批量 retain。** 使用此扩展时，`MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true` 在启动时失败：批处理作业在服务器的 LLM 上提交。
- **仅限 LLM 调用。** 嵌入和重排序保留其自己的配置。
- **生命周期：** `on_startup()` 在内存引擎初始化时运行，在任何 LLM 调用之前，`on_shutdown()` 在其关闭时运行。
- **启动检查：** 启动时的连接检查使用服务器自身的 LLM。如果它没有可用的密钥（例如，网关没有为服务器提供的密钥），请设置 `MEMORANEXUS_API_SKIP_LLM_VERIFICATION=true`。

在 API 和每个 worker 中加载相同的扩展：没有它的 worker 会在服务器的 LLM 上运行合并和刷新。

[`bank-llm-routing`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/bank-llm-routing) 社区扩展根据配置中的银行 ID 和操作模式进行路由，是该接口的一个工作示例。

---

## 编写自定义扩展

### 扩展基础

扩展是通过环境变量加载的 Python 类：

```bash
MEMORANEXUS_API_<TYPE>_EXTENSION=mypackage.module:MyExtensionClass
```

配置通过带前缀的环境变量传递：

```bash
MEMORANEXUS_API_<TYPE>_SOME_CONFIG=value
# Extension receives: {"some_config": "value"}
```

所有扩展都支持生命周期钩子：
- `on_startup()` - 应用程序启动时调用
- `on_shutdown()` - 应用程序关闭时调用

扩展可以访问一个 `ExtensionContext`，它提供：
- `run_migration(schema)` - 为模式运行数据库迁移
- `get_memory_engine()` - 获取 MemoryEngine 接口

### 运送您自己的数据库迁移

保持自己状态的扩展返回其 Alembic 修订文件所在的目录，它们在与 MemoraNexus 自身的相同迁移运行中应用 — 相同的排序保证，相同的 `alembic_version` 表：

```python
class MyExtension(TenantExtension):
    def alembic_version_locations(self) -> list[str]:
        return [str(Path(__file__).parent / "alembic" / "versions")]
```

该目录仅包含修订文件 — 没有 `env.py`；MemoraNexus 自身的配置模式和连接。树独立于 MemoraNexus 的：给它第一个修订版 `down_revision = None` 和一个名为您的扩展的 `branch_labels`，以便操作员可以寻址它（`alembic upgrade <label>@head`）。

独立的分支之间没有顺序。需要一个 MemoraNexus 表首先存在的修订必须明确说明这一点，这对其进行了排序，而不使 MemoraNexus 的修订成为其父级：

```python
depends_on = ("a1b2c3d4e5f6",)   # a MemoraNexus revision id
```

不存在的目录会被跳过并发出警告，而不是导致迁移失败 — 配置错误的扩展绝不能留下无法迁移的数据库。

### 示例：带有 JWT 的自定义 TenantExtension

```python
import jwt
from memoranexus_api.extensions import TenantExtension, TenantContext, AuthenticationError

class JwtTenantExtension(TenantExtension):
    def __init__(self, config: dict[str, str]):
        super().__init__(config)
        self.jwt_secret = config.get("jwt_secret")
        if not self.jwt_secret:
            raise ValueError("MEMORANEXUS_API_TENANT_JWT_SECRET is required")

    async def authenticate(self, context: RequestContext) -> TenantContext:
        token = context.api_key
        if not token:
            # Optional headers dict is forwarded in HTTP/MCP error responses
            raise AuthenticationError("Bearer token required")

        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            tenant_id = payload.get("tenant_id")
            if not tenant_id:
                raise AuthenticationError("Missing tenant_id in token")
            return TenantContext(schema_name=f"tenant_{tenant_id}")
        except jwt.InvalidTokenError as e:
            raise AuthenticationError(str(e))
```

`AuthenticationError` 接受一个可选的 `headers` 字典，该字典在 HTTP 和 MCP 错误响应中转发。这对于返回自定义标头（如 `WWW-Authenticate`）很有用：

```python
raise AuthenticationError(
    "Authorization required",
    headers={"WWW-Authenticate": 'Bearer realm="example"'},
)
```

### 读取额外的请求标头

`RequestContext` 将 `Authorization` 标头作为 `api_key` 携带。要在*不同*标头上进行身份验证 — 例如，当网关用一个共享身份终止身份验证并单独转发每个调用者的身份时 — 命名您要转发的标头：

```bash
MEMORANEXUS_API_EXTENSION_PASSTHROUGH_HEADERS=x-user-assertion
```

它们作为 `context.extra_headers` 可用，按键名的小写形式索引：

```python
async def authenticate(self, context: RequestContext) -> TenantContext:
    assertion = context.extra_headers.get("x-user-assertion")
    if not assertion:
        raise AuthenticationError("x-user-assertion header required")

    user_id = verify_assertion(assertion)  # your verification
    return TenantContext(schema_name=f"tenant_{user_id}")
```

这在 HTTP 和 MCP 传输上都有效，并且相同的 `RequestContext` 传递给 `OperationValidatorExtension` 钩子，因此验证器可以根据在此解析的身份强制执行规则。

仅转发您列出的标头，并且仅在请求中存在时转发。该变量默认未设置，因此除非您选择加入，否则扩展看不到任何标头数据。

发送**多次**的标头根本不会转发，并且会记录警告。没有安全的方法在副本之间进行选择 — 代理可以在客户端提供的值之前或之后附加其受信任的值 — 因此读取它的扩展什么都看不到并拒绝请求，而不是静默接受可能被伪造的值。确保您的代理*替换*它注入的身份标头，而不是追加到它上面。

:::caution 延迟操作
`extra_headers` 描述正在服务的请求。稍后运行的操作 — 队列化的 retain、计划的合并、心智模型刷新 — 由没有请求背景的后台 worker 执行，因此它们的 `RequestContext` 不携带任何标头。在请求时对标头进行授权；不要依赖它在响应后继续的工作内部。
:::

### 示例：自定义 HttpExtension

```python
from fastapi import APIRouter
from memoranexus_api.extensions import HttpExtension

class MyHttpExtension(HttpExtension):
    def get_router(self, memory: MemoryEngine) -> APIRouter:
        router = APIRouter()

        @router.get("/hello")
        async def hello():
            return {"message": "Hello from extension!"}

        @router.post("/custom/{bank_id}/action")
        async def custom_action(bank_id: str):
            # Access memory engine for database operations
            pool = await memory._get_pool()
            # ... custom logic
            return {"status": "ok"}

        return router

    def get_root_router(self, memory: MemoryEngine) -> APIRouter | None:
        """Optional: mount routes at the application root (not under /ext/)."""
        router = APIRouter()

        @router.get("/.well-known/my-metadata")
        async def metadata():
            return {"version": "1.0"}

        return router
```

来自 `get_router` 的路由在 `/ext/hello`、`/ext/custom/{bank_id}/action` 等处可用。
来自 `get_root_router` 的路由挂载在应用根目录（例如，`/.well-known/my-metadata`）。

### 示例：自定义 OperationValidatorExtension

```python
from memoranexus_api.extensions import (
    OperationValidatorExtension,
    ValidationResult,
    PrecheckContext,
    RetainContext,
    RecallContext,
    ReflectContext,
    RetainResult,
)

class MyValidator(OperationValidatorExtension):
    # Pre-body validation (optional)
    async def precheck(self, ctx: PrecheckContext) -> ValidationResult:
        if ctx.content_length is not None and ctx.content_length > 10_000_000:
            return ValidationResult.reject("Payload is too large")
        return ValidationResult.accept()

    # Pre-operation validation (required)
    async def validate_retain(self, ctx: RetainContext) -> ValidationResult:
        # Implement your validation logic
        return ValidationResult.accept()
        # Or reject: return ValidationResult.reject("Reason")

    async def validate_recall(self, ctx: RecallContext) -> ValidationResult:
        return ValidationResult.accept()

    async def validate_reflect(self, ctx: ReflectContext) -> ValidationResult:
        return ValidationResult.accept()

    # Post-operation hooks (optional)
    async def on_retain_complete(self, result: RetainResult) -> None:
        # Log usage, update metrics, send notifications, etc.
        pass
```

`precheck` 在读取或反序列化请求体之前运行。它的
`PrecheckContext.content_length` 是解析后的 `Content-Length` 标头作为一个
整数，或者当标头缺失或无法解析时（例如，
分块传输编码）为 `None`。使用它进行便宜的大小感知配额或成本保护；完整的 `validate_*` 钩子在解析后仍然运行，并应强制执行精确的
每操作限制。

#### 内存策展钩子

策展内存（`PATCH /v1/default/banks/{bank_id}/memories/{memory_id}`：
编辑、无效化或回滚）有其自己的一对钩子，除了首先运行的
`validate_bank_write` 访问检查之外：

- `validate_memory_update(ctx: MemoryUpdateContext)` 在任何工作之前运行。
  上下文携带请求的 `text`（编辑时）、请求的 `state`，
  以及 `edits_fields`。在此处拒绝以拒绝策展；返回的
  `status_code` 将传递到 HTTP 响应。
- `on_memory_update_complete(result: MemoryUpdateResult)` 在更改
  提交后运行一次。`result.action` 是 `edit`、`invalidate`、`revert` 或 `reason`，
  并且 `result.reembedded_tokens` 是引擎再次嵌入的文本大小
  （纯无效化或仅原因更新为 0）。编辑或回滚
  重新嵌入内存并重新合并银行，因此如果策展应该与摄入该文本相同，这是计量的数字。

#### 传输归档导入钩子

导入传输归档（文档导入或整个银行恢复）将
预先提取的事实带入银行，而无需运行业务事实提取：

- `validate_import(ctx: ImportContext)` 在提交时运行，在存储或排队之前
  归档。`ctx.documents` 列出归档的文档
  （`ImportArchiveDocument`：`document_id` 和原始 `content`），因此验证器可以为配额或成本检查调整导入大小。拒绝直接到达调用者。
  默认接受。
- 然后向 `on_retain_complete` 报告每个导入的文档
  带有 `result.source == RetainSource.IMPORT`、零 LLM 令牌计数和
  `processed_content_tokens=0`。使用 `source` 将导入与
  重新 retain 区分开来，后者的所有块都已去重，这也报告
  `processed_content_tokens=0`；普通保留报告 `RetainSource.RETAIN`。

在同一实例内克隆银行不是导入：它既不受到
`validate_import` 的门控，也不向 `on_retain_complete` 报告。

#### 将调用者限制在标签范围内

当几个人共享一个银行，并且标签分隔每个人可以看到的内容时，
`resolve_tag_scope` 将调用者的每个操作固定到一个标签过滤器。返回
调用者可访问的数据必须满足的标签组（它们是 AND 连接的），或者
`None` 表示没有限制：

```python
from memoranexus_api.engine.search.tags import TagGroupLeaf
from memoranexus_api.extensions import OperationValidatorExtension, TagScopeContext


class TeamScopes(OperationValidatorExtension):
    async def resolve_tag_scope(self, ctx: TagScopeContext):
        user = ctx.request_context.api_key_id  # or whatever your tenant extension resolved
        # Dan reads his own memories plus the shared team rules.
        return [TagGroupLeaf(tags=[f"user:{user}", "kind:rule"], match="any_strict")]
```

引擎将范围与调用者发送的任何过滤器组合，因此调用者
可以缩小其视图但永远不能扩大它：

- **过滤读取** — recall、reflect（以及它运行的每个工具）、内存、
  文档和心智模型列表、观察范围、标签列表、内存
  图、时间序列、实体和实体图，以及知识库
  树、搜索和导出 — 只能看到范围内的行。实体计数
  在可见内存上重新计算。
- **按 ID 读取和写入** — 内存、文档及其块、心智
  模型或知识页 — 当项目超出范围时回答 `404`。
  命名范围外现有文档的 retain 将被拒绝（`403`），
  因为替换或追加它会触及其他人的文本。
- **源文本跟随文档。** 内存可以通过其自己的
  标签可见（例如，从某人的私人笔记中提取的 `kind:rule` 事实），而
  笔记不可见。只有当
  *文档的*标签通过过滤器时，才返回其块和文档文本。这适用于每个带标签过滤器的 recall
  和 reflect，无论是否有扩展。
- **心智模型和知识页** 由有范围的调用者创建或更新
  必须携带范围内的标签（`403` 否则 — 调用者无法看到
  它创建的），并在其触发器中记录范围（`scope_tag_groups`），
  每个刷新都与模型自己的过滤器 AND，因此它们永远不能
  从其创建者无法阅读的内存中构建。后台刷新运行
  无范围，并依赖于记录的 scope。记录的 scope 只会缩小
  模型，并且不能通过 API 编辑：要删除它，请重新创建模型。

使用 `_strict` 匹配模式：非严格模式还承认无标签的行，并且
无标签的心智模型是从整个银行构建的。

**写入是单独的权限。** 调用者可以读取共享范围而
不被允许更改它。`resolve_write_tag_scope` 返回调用者可以
写入的标签，作为 shell 风格的模式（`user:dan`、`project:*`），或者 `None` 表示没有限制（默认）：

```python
class TeamScopes(OperationValidatorExtension):
    async def resolve_write_tag_scope(self, ctx: TagScopeContext):
        user = ctx.request_context.api_key_id
        # Everyone writes their own memories; only Kate writes the team rules.
        return [f"user:{user}", "kind:rule"] if user == "kate" else [f"user:{user}"]
```

调用者写入或更改的任何东西上的每个标签都必须匹配其中之一
模式，否则写入将被拒绝，并带有 `403`（调用者甚至无法读取的项目仍然回答 `404`）。无标签项目属于所有人，因此受限写入者不能生成或更改一个。这涵盖：

- **retain**（文本和文件）：每个项目的标签和批次的 `document_tags`，
  以及 retain 策略的 [实体标签](./api/memory-banks#entity-labels) 添加的每个标签
  带有 `tag: true`（`key:value` 用于每个允许的值，`key:*` 用于开放词汇表），以及显式 `observation_scopes`（`"shared"` 写入无标签
  观察）。它们在提取之前进行检查，因此被拒绝的 retain 成本
  没有 LLM 调用；
- **内存和文档**：编辑、无效化或清除内存的观察
  ；更新（包括新标签）、重新处理或删除文档；
- **心智模型和知识页**：创建一个（其标签）、更新、
  刷新、清除或删除一个，以及重命名、移动或删除一个
  知识节点（其下的每个页面，以及它移动到的文件夹）；
- **指令**：创建、更新或删除一个。无标签指令
  指导每个人的 reflect，因此受限写入者不能创建一个。

指令像 reflect 读取它们一样读取：无标签指令适用于
所有人，带标签的指令仅在调用者的读取范围内适用。

整个银行操作不受标签影响地触及每个内存，因此具有
读取或写入范围的调用者根本无法运行它们（`403`）：导出、克隆和导入、
清除银行的内存或观察、删除银行、更改或
重置其配置、任务或处置，以及在请求上运行（或重试失败的）
合并。引擎在 scoped 调用者自己的写入后排队的合并仍然运行。操作状态从不向
scoped 调用者返回原始任务负载。非标签范围的读取（统计信息、webhooks）仍然通过
`validate_bank_read` / `validate_bank_write`，它们只能允许或拒绝它们。

#### 延迟操作

除了 `accept` 和 `reject` 之外，`validate_*` 钩子还可以要求
worker **重新排队** 操作以供将来时间通过抛出
`DeferOperation`。使用它进行背压（上游速率限制、
配额窗口尚未打开、依赖项预热） — 与重试不同，它
不会增加 `retry_count` 或写入 `error_message`。worker
将 `next_retry_at` 设置为您的 `exec_date`，并且在达到该时间之前，任务对
查询不可见。

```python
from datetime import datetime, timedelta, timezone

from memoranexus_api.extensions import (
    DeferOperation,
    OperationValidatorExtension,
    RetainContext,
    ValidationResult,
)


class QuotaAwareValidator(OperationValidatorExtension):
    async def validate_retain(self, ctx: RetainContext) -> ValidationResult:
        if not await self._quota_available(ctx.bank_id):
            raise DeferOperation(
                exec_date=datetime.now(timezone.utc) + timedelta(minutes=5),
                reason="bank quota window exhausted",
            )
        return ValidationResult.accept()
```

`DeferOperation` 是**仅限 worker**：不要从
`validate_recall` 或 `validate_reflect` 在同步 HTTP 请求
路径中抛出它 — 没有队列可以延迟，它将表现为 500。

在 worker 内部，`ctx.request_context.operation_id` 是
正在运行的操作的 id（同步请求上的 `None`；对于折叠成一个执行的保留，主要操作的 id）。决定操作根本不应该运行的钩子，而不是失败，可以使用
`self.context.get_memory_engine().cancel_operation(...)` 取消它，
然后抛出 `DeferOperation`：该行保持 `cancelled` 并且没有记录失败。

### 示例：自定义 MCPExtension

```python
from mcp.server.fastmcp import FastMCP
from memoranexus_api.extensions import MCPExtension
from memoranexus_api.engine import MemoryEngine

class MyMCPExtension(MCPExtension):
    async def register_tools(self, mcp: FastMCP, memory: MemoryEngine) -> None:
        @mcp.tool()
        async def custom_search(query: str) -> str:
            """Custom MCP tool for specialized search."""
            # Access memory engine for operations
            pool = await memory._get_pool()
            # ... custom logic
            return f"Results for: {query}"
```

### 示例：自定义 LLMRequestExtension

```python
from memoranexus_api.config import LLMMemberConfig
from memoranexus_api.extensions import (
    LLMRequestExtension,
    LLMRequestOverrides,
    LLMRequestRefused,
    LLMRequestTarget,
)


class PerCustomerLLMs(LLMRequestExtension):
    def __init__(self, config: dict[str, str]) -> None:
        super().__init__(config)
        self.keys = load_keys(config["keys_file"])  # your own store: {(schema, bank_id): key}

    async def resolve(self, target: LLMRequestTarget) -> LLMRequestOverrides | None:
        key = self.keys.get((target.schema, target.bank_id))
        if key is None:
            # Refuse rather than return None: None sends the call on the server's own LLM.
            raise LLMRequestRefused(f"no LLM key for bank {target.bank_id!r}")
        if target.operation == "reflect":
            # A stronger model for reflect, on the customer's own account.
            return LLMRequestOverrides(llm=LLMMemberConfig(provider="anthropic", model="claude-sonnet-5-5", api_key=key))
        return LLMRequestOverrides(api_key=key, headers={"x-customer": target.bank_id})
```

`resolve` 在每次 LLM 调用上运行，因此缓存任何缓慢的内容。银行 ID 仅在租户模式内唯一 — 多租户部署必须也键入 `target.schema`，否则一个租户可以将银行命名为另一个租户的名称并被计费到其密钥。`LLMRequestOverrides` 将 LLM 和密钥排除在其 `repr` 之外；也将它们排除在您自己的日志之外。

---

## 部署自定义扩展

### 使用 Docker

扩展未捆绑在镜像中。在 MemoraNexus 之上构建一个，安装您扩展的依赖项并将其复制进去。显式安装到镜像的 virtualenv 中 — 它是由 `uv sync` 创建的，并且本身不提供任何 `pip`，因此裸 `pip install` 落在服务器看不到的地方：

```dockerfile
# Build memoranexus:local before using this example.
FROM memoranexus:local

RUN uv pip install --python /app/api/.venv/bin/python --no-cache \
      'PyJWT[crypto]>=2.12.0' 'httpx>=0.27.0'

COPY my_extension /app/extensions/my_extension
ENV PYTHONPATH=/app/extensions

# Fail the build, not the first request, if it isn't importable.
RUN /app/api/.venv/bin/python -c "import my_extension"
```

然后将服务指向该镜像，并将扩展的变量作为环境传递。给予 API 和 worker 容器相同的扩展配置 — worker 使用租户扩展来枚举后台合并的模式。

请参阅 [扩展注册表 README](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-extensions/README.md#docker-packaging) 获取完整配方。

### 裸机

将您的扩展包安装在与 MemoraNexus 相同的 Python 环境中：

```bash
# Install MemoraNexus
pip install memoranexus-api

# Install your extension package
pip install ./my-extensions
# or
pip install my-extensions-package

# Configure
export MEMORANEXUS_API_TENANT_EXTENSION=my_extensions.auth:JwtTenantExtension
export MEMORANEXUS_API_TENANT_JWT_SECRET=your-secret

# Run
memoranexus-api
```

---

## 贡献扩展

如果您构建了解决常见用例的扩展，例如：

- 身份验证提供商（OAuth、SAML、API 网关）
- 速率限制或配额管理
- 审计日志集成
- 指标导出器（Datadog、New Relic 等）
- 特定平台的自定义 HTTP 端点

[打开功能请求](https://github.com/CalmBuilder/MemoraNexus/issues/new?template=feature_request.yml)，附上您仓库的链接，我们可以将其列在 [扩展注册表](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-extensions/README.md) 中。MemoraNexus 不接受团队外部的拉取请求，因此团队添加注册表条目。该 README 涵盖了扩展布局、开发工作流程和 Docker 打包。

扩展位于服务器之外，以便安装 MemoraNexus 不会拉入供应商的客户端库，并且更改扩展不需要 MemoraNexus 版本。只有不添加依赖项并对任何部署都有用的扩展（`ApiKeyTenantExtension`、`MemoryDefenseRegexExtension`）保留在 `memoranexus_api.extensions.builtin` 中。
