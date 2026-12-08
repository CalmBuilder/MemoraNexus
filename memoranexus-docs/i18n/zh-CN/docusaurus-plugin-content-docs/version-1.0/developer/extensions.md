> **包可用性：** 目前未发布 MemoraNexus 品牌的软件包。本页上的包管理器安装命令仅为历史示例，在配置了受信任的发行版之前，请勿运行。请使用本仓库中的源代码；在支持的 Linux 系统上，从仓库根目录使用 `./app.sh start` 启动服务器。各个集成需要单独验证。

# 扩展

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

验证 [Supabase](https://supabase.com) JWT，并为每个经过身份验证的用户提供其自己的 PostgreSQL 模式。它现在位于 [扩展注册表](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/supabase-tenant)，其中记录了其配置并提供了一个 Dockerfile，用于构建包含它的镜像。

:::warning 0.9.3 中的破坏性变更
直到 0.9.2 版本，此扩展是内置的，位于 `memoranexus_api.extensions.builtin.supabase_tenant`。该路径已不存在，因此仍指向它的安装会在启动时因 `ModuleNotFoundError` 而失败。将扩展添加到您的镜像中并设置 `MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_supabase_tenant:SupabaseTenantExtension`。所有 `MEMORANEXUS_API_TENANT_*` 设置和模式命名均未更改。
:::

**外部：StaticKeysTenantExtension**

一种完全自托管的多用户模式：用户及其 API 密钥在环境变量中声明（无需外部身份提供商，无需用户表）。每个用户映射到其自己的 PostgreSQL 模式（`{prefix}_{user_id}`），在首次访问时按需配置，从而在用户之间提供数据库级别的内存隔离。多个 API 密钥可以映射到同一个用户和模式。

用户 ID 不区分大小写：它们在构建模式名称之前会被转换为小写（并将连字符标准化为下划线），因此 `Rafael`、`rafael` 和 `RAFAEL` 都解析为相同的租户模式。

它位于 [扩展注册表](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/static-keys-tenant)，其中记录了其配置并提供了一个 Dockerfile，用于构建包含它的镜像。

对于具有每个租户独立模式的其他多租户设置（例如基于自定义 JWT 的身份验证），请实现自定义的 `TenantExtension`。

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
- 速率限制和配额执行
- 权限检查和内容过滤
- 审计日志和使用跟踪
- 自定义指标收集

**无内置实现** - 根据您的要求实现您自己的。

`self.context` 是进程范围的扩展上下文 — 用于进程全局句柄，如 `get_memory_engine()`。它不包含每请求状态：从每个钩子的自有参数中获取租户和银行（`ctx.bank_id` 和 `ctx.request_context`，后者持有由租户扩展解析的身份）。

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

### 分发您自己的数据库迁移

保持自身状态的扩展会返回保存其 Alembic 修订文件的目录，这些文件将与 MemoraNexus 自身的在同一迁移运行中应用 — 相同的排序保证，相同的 `alembic_version` 表：

```python
class MyExtension(TenantExtension):
    def alembic_version_locations(self) -> list[str]:
        return [str(Path(__file__).parent / "alembic" / "versions")]
```

该目录仅包含修订文件 — 没有 `env.py`；MemoraNexus 自身的配置模式和连接。树独立于 MemoraNexus 的：为其第一个修订版赋予 `down_revision = None` 和一个名为您的扩展的 `branch_labels`，以便操作员可以寻址它（`alembic upgrade <label>@head`）。

独立的分支之间没有排序关系。需要 MemoraNexus 表首先存在的修订版必须明确说明这一点，这会对它进行排序，而不使其成为 MemoraNexus 的父级：

```python
depends_on = ("a1b2c3d4e5f6",)   # a MemoraNexus revision id
```

不存在的目录将被跳过并发出警告，而不是导致迁移失败 — 配置错误的扩展绝不能导致数据库不可迁移。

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

`AuthenticationError` 接受一个可选的 `headers` 字典，该字典将在 HTTP 和 MCP 错误响应中转发。这对于返回自定义标头（如 `WWW-Authenticate`）很有用：

```python
raise AuthenticationError(
    "Authorization required",
    headers={"WWW-Authenticate": 'Bearer realm="example"'},
)
```

### 读取其他请求标头

`RequestContext` 将 `Authorization` 标头作为 `api_key` 携带。要在 *不同* 标头上进行身份验证 — 例如，当网关用一个共享身份终止身份验证并分别转发每个调用者的身份时 — 命名您要转发的标头：

```bash
MEMORANEXUS_API_EXTENSION_PASSTHROUGH_HEADERS=x-user-assertion
```

它们作为 `context.extra_headers` 可用，键为小写名称：

```python
async def authenticate(self, context: RequestContext) -> TenantContext:
    assertion = context.extra_headers.get("x-user-assertion")
    if not assertion:
        raise AuthenticationError("x-user-assertion header required")

    user_id = verify_assertion(assertion)  # your verification
    return TenantContext(schema_name=f"tenant_{user_id}")
```

这在 HTTP 和 MCP 传输上都有效，并且相同的 `RequestContext` 被传递给 `OperationValidatorExtension` 钩子，因此验证器可以根据在此处解析的身份强制执行规则。

仅转发您列出的标头，并且仅在请求中存在时转发。默认情况下，变量未设置，因此除非您选择加入，否则扩展看不到任何标头数据。

发送 **多次** 的标头根本不会转发，并且会记录警告。没有安全的方法在副本之间进行选择 — 代理可能会在其信任的值之前或之后附加客户端提供的值 — 因此读取它的扩展什么也看不到并拒绝请求，而不是静默接受可能被欺骗的值。确保您的代理 *替换* 它注入的身份标头，而不是追加到它。

:::caution 延迟操作
`extra_headers` 描述正在服务的请求。稍后运行的操作 — 队列化的 retain、计划的合并、心理模型刷新 — 由没有请求跟随它们的后台工作者执行，因此它们的 `RequestContext` 不带有任何标头。在请求时对标头进行授权；不要依赖它在响应后继续的工作内部。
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
来自 `get_root_router` 的路由挂载在应用程序根目录（例如 `/.well-known/my-metadata`）。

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

`precheck` 在读取或反序列化请求主体之前运行。它的
`PrecheckContext.content_length` 是解析后的 `Content-Length` 标头作为整数，或者当标头缺失或无法解析时为 `None`（例如，分块传输编码）。用它来做便宜的感知大小的配额或成本保护；完整的 `validate_*` 钩子在解析后仍然运行，并且应该强制执行精确的每操作限制。

#### 内存策展钩子

策展内存（`PATCH /v1/default/banks/{bank_id}/memories/{memory_id}`：编辑、无效化或回滚）除了首先运行的 `validate_bank_write` 访问检查外，还有自己的一对钩子：

- `validate_memory_update(ctx: MemoryUpdateContext)` 在任何工作之前运行。
  上下文携带请求的 `text`（编辑时）、请求的 `state`，
  以及 `edits_fields`。在此处拒绝以拒绝策展；返回的
  `status_code` 将传递到 HTTP 响应。
- `on_memory_update_complete(result: MemoryUpdateResult)` 在更改提交后运行一次。`result.action` 是 `edit`、`invalidate`、`revert` 或 `reason`，
  并且 `result.reembedded_tokens` 是引擎再次嵌入的文本的大小（纯无效化或仅原因更新为 0）。编辑或回滚会重新嵌入内存并重新合并银行，因此如果策展的成本应与摄入该文本相同，则这是计量的数字。

#### 将调用者限制在标签范围内

当几个人共享一个银行，并且标签分离每个人可以看到的内容时，
`resolve_tag_scope` 将调用者的每个操作固定到一个标签过滤器。返回
调用者可访问数据必须满足的标签组（它们是 AND 连接的），或者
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

引擎将范围与调用者发送的任何过滤器组合，因此调用者可以缩小其视图但永远不能扩大它：

- **过滤读取** — recall、reflect（以及它运行的每个工具）、内存、
  文档和心理模型列表、观察范围、标签列表、内存图、时间序列、实体和实体图，以及知识库树、搜索和导出 — 只能看到范围内的行。实体计数是在可见内存上重新计算的。
- **按 ID 读取和写入** — 内存、文档及其块、心理模型或知识页 — 当项目超出范围时回答 `404`。
  命名范围外现有文档的 retain 会被拒绝（`403`），
  因为替换或追加它会触及别人的文本。
- **源文本遵循文档。** 内存可以通过其自己的标签可见（例如，从某人的私人笔记中提取的 `kind:rule` 事实），而笔记本身不可见。只有当 *文档* 的标签通过过滤器时，才返回其块和文档文本。这适用于每个带标签过滤器的 recall 和 reflect，无论是否有扩展。
- **由作用域调用者创建或更新的** 心理模型和知识页必须携带范围内的标签（`403` 否则 — 调用者无法看到它创建的内容），并在其触发器中记录范围（`scope_tag_groups`），
  每个刷新都会将其与模型自身的过滤器进行 AND 运算，因此它们永远不能从其创建者无法阅读的内存中构建。后台刷新在无作用域下运行，并依赖于记录的该范围。记录的 scope 只会缩小模型，并且不能通过 API 进行编辑：要删除它，请重新创建模型。

使用 `_strict` 匹配模式：非严格模式还承认无标签的行，并且无标签的心理模型是从整个银行构建的。

**写入是单独的权限。** 调用者可以在不被允许更改的情况下读取共享范围。`resolve_write_tag_scope` 返回调用者可以写入的标签，作为 shell 风格的模式（`user:dan`、`project:*`），或者 `None` 表示没有限制（默认）：

```python
class TeamScopes(OperationValidatorExtension):
    async def resolve_write_tag_scope(self, ctx: TagScopeContext):
        user = ctx.request_context.api_key_id
        # Everyone writes their own memories; only Kate writes the team rules.
        return [f"user:{user}", "kind:rule"] if user == "kate" else [f"user:{user}"]
```

调用者写入或更改的任何东西上的每个标签都必须匹配其中一个模式，否则写入将被拒绝并出现 `403`（调用者甚至无法读取的项目仍然回答 `404`）。无标签的项目属于所有人，因此受限的写入者不能生成或更改它。这涵盖：

- **retain**（文本和文件）：每个项目的标签和批次的 `document_tags`，
  以及 retain 策略的 [实体标签](./api/memory-banks#entity-labels) 添加的每个标签
  带有 `tag: true` 的可能值（`key:value` 对于每个允许的值，`key:*` 对于开放词汇表），以及显式的 `observation_scopes`（`"shared"` 写入无标签观察结果）。它们在提取之前进行检查，因此被拒绝的 retain 不会产生 LLM 调用成本；
- **内存和文档**：编辑、无效化或清除内存的观察结果；更新（包括新标签）、重新处理或删除文档；
- **心理模型和知识页**：创建一个（其标签）、更新、刷新、清除或删除一个，以及重命名、移动或删除一个知识节点（其下的每个页面，以及它移动到的文件夹下的页面）；
- **指令**：创建、更新或删除一个。无标签指令指导每个人的 reflect，因此受限的写入者不能创建一个。

指令像 reflect 读取它们一样被读取：无标签指令适用于所有人，带标签的指令仅适用于调用者的读取范围内。

全库操作不受标签影响地触及每个内存，因此具有读取或写入范围的调用者根本无法运行它们（`403`）：导出、克隆和导入、清除银行的内存或观察结果、删除银行、更改或重置其配置、任务或处置，以及在请求上运行（或重试失败的）合并。引擎在作用域调用者自己的写入之后排队的合并仍然运行。操作状态从不向作用域调用者返回原始任务负载。非标签作用域的读取（统计信息、webhooks）仍然通过 `validate_bank_read` / `validate_bank_write`，它们只能允许或拒绝它们。

#### 延迟操作

除了 `accept` 和 `reject` 之外，`validate_*` 钩子还可以要求
工作者 **重新排队** 操作以供将来时间通过引发
`DeferOperation`。用于背压（上游速率限制、配额窗口尚未打开、依赖项预热）— 与重试不同，它
不会增加 `retry_count` 或写入 `error_message`。工作者
将 `next_retry_at` 设置为您的 `exec_date`，并且在达到该时间之前，任务对索赔查询不可见。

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

`DeferOperation` 是 **仅限工作者**：不要从
`validate_recall` 或 `validate_reflect` 在同步 HTTP 请求路径中引发它 — 没有队列可以延迟，它将表现为 500。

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

---

## 部署自定义扩展

### 使用 Docker

扩展未捆绑在镜像中。在 MemoraNexus 之上构建一个，安装您扩展的依赖项并将其复制进去。显式安装到镜像的 virtualenv 中 — 它是由 `uv sync` 创建的，并且不提供自己的 `pip`，因此裸的 `pip install` 落在服务器看不到的地方：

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

然后将服务指向该镜像，并将扩展的变量作为环境传递。给 API 和工作容器提供相同的扩展配置 — 工作者使用租户扩展来枚举后台合并的模式。

请参阅 [扩展注册表 README](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-extensions/README.md#docker-packaging) 以获取完整配方。

### 裸金属

在与 MemoraNexus 相同的 Python 环境中安装您的扩展包：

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

[打开功能请求](https://github.com/CalmBuilder/MemoraNexus/issues/new?template=feature_request.yml) 并链接到您的仓库，我们可以将其列在 [扩展注册表](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-extensions/README.md) 中。MemoraNexus 不接受团队外部的拉取请求，因此团队添加注册表条目。该 README 涵盖了扩展布局、开发工作流程和 Docker 打包。

扩展位于服务器之外，以便安装 MemoraNexus 不会拉入供应商的客户端库，并且更改扩展不需要 MemoraNexus 发行版。只有那些不添加依赖项且对任何部署都有用的扩展（`ApiKeyTenantExtension`、`MemoryDefenseRegexExtension`）保留在 `memoranexus_api.extensions.builtin` 中。
