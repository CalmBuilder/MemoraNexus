> **软件包获取：**[GitHub v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) 提供 Python wheel 和源码归档。本项目尚未配置可信的公共 PyPI 或 npm 仓库。包管理器示例可能需要单独配置可信索引，或使用自行构建的制品及其依赖。在受支持的 Linux 系统上，可在源码目录使用 `./app.sh start` 启动服务。请分别验证各项集成。

# 扩展 {#extensions}

扩展让你无需修改核心代码，就能定制和增加 MemoraNexus 的行为。例如，可以接入多租户、自定义认证、额外 HTTP 接口和操作钩子。

---

## 可用扩展 {#available-extensions}

### TenantExtension {#tenantextension}

负责多租户和 API 密钥认证：验证请求，并确定数据库操作使用的 PostgreSQL schema，以在数据库层面隔离租户。

**内置：ApiKeyTenantExtension**

这是一个简单实现，从环境变量读取 API 密钥进行验证；所有认证通过的请求使用 `MEMORANEXUS_API_DATABASE_SCHEMA` 指定的 schema，默认是 `public`。

```bash
MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_api.extensions.builtin.tenant:ApiKeyTenantExtension
MEMORANEXUS_API_TENANT_API_KEY=your-secret-key
```

**不再内置：SupabaseTenantExtension**

该扩展验证 [Supabase](https://supabase.com) 的 JWT，为每个通过认证的用户使用独立的 PostgreSQL schema。它现位于[扩展注册表](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/supabase-tenant)；其中有配置说明和构建镜像的 Dockerfile。

:::warning 0.9.3 中的破坏性变更
到 0.9.2 为止，此扩展内置于 `memoranexus_api.extensions.builtin.supabase_tenant`。该路径现已不存在，仍指向它的安装会以 `ModuleNotFoundError` 启动失败。请将扩展加入镜像，并设置 `MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_supabase_tenant:SupabaseTenantExtension`。所有 `MEMORANEXUS_API_TENANT_*` 设置和 schema 命名保持不变。
:::

**外部扩展：StaticKeysTenantExtension**

这是完全自托管的多用户方案：在环境变量中声明用户及其 API 密钥，无需外部身份提供方或用户表。每个用户映射到自己的 PostgreSQL schema（`{prefix}_{user_id}`），首次访问时按需创建，在数据库层面隔离用户记忆。多个 API 密钥可以映射到同一用户及 schema。

用户 ID 不区分大小写：生成 schema 名称前会转为小写，并将连字符规范为下划线，因此 `Rafael`、`rafael` 和 `RAFAEL` 指向同一租户 schema。

它位于[扩展注册表](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/static-keys-tenant)，其中有配置说明和构建镜像的 Dockerfile。

其他需要为各租户使用独立 schema 的方案，例如基于自定义 JWT 的认证，可以自行实现 `TenantExtension`。

:::warning MCP 认证优先级
设置 `MEMORANEXUS_API_MCP_AUTH_TOKEN` 后，MCP 使用该静态令牌认证，不会继续调用 `TenantExtension.authenticate_mcp()` 或通过租户扩展重新认证。若依赖租户扩展进行 MCP 身份和租户隔离，请使用扩展认证路径，并验证部署中的操作访问控制。
:::

---

### HttpExtension {#httpextension}

在 `/ext/` 路径前缀下增加自定义 HTTP 接口，适合添加与 MemoraNexus 记忆引擎集成的领域专用 API。

它提供两个路由方法：

- `get_router(memory)`：返回挂载在 `/ext/` 下的 FastAPI 路由。
- `get_root_router(memory)`：返回挂载在应用根路径的 FastAPI 路由，适合 well-known 端点等必须位于特定路径的接口；默认返回 `None`。

**没有内置实现**：需要自己实现扩展来添加接口。

:::caution 扩展路由的访问控制
挂载扩展路由不会自动为其注入认证依赖。请为自定义接口自行接入认证、授权和正确的租户上下文，并在部署环境验证；下面的路由示例仅展示结构，不能直接视为受保护的接口。
:::

```bash
MEMORANEXUS_API_HTTP_EXTENSION=mypackage.ext:MyHttpExtension
```

---

### OperationValidatorExtension {#operationvalidatorextension}

在 retain、recall、reflect 等操作中接入验证和监控。用途包括：

- 限流和配额控制。
- 权限检查和内容过滤。
- 审计日志和用量跟踪。
- 采集自定义指标。

**没有内置实现**：请根据需要自行实现。

`self.context` 是整个进程共享的扩展上下文，适合存放 `get_memory_engine()` 这类进程级资源；它不保存每次请求的状态。租户和记忆库应从每个钩子自己的参数中读取：`ctx.bank_id` 和 `ctx.request_context`，后者包含租户扩展解析的身份。

```bash
MEMORANEXUS_API_OPERATION_VALIDATOR_EXTENSION=mypackage.validators:MyValidator
```

---

### MCPExtension {#mcpextension}

在 MemoraNexus MCP（Model Context Protocol）服务中注册额外工具，让外部包无需修改核心代码即可添加自定义工具。

**没有内置实现**：请自行实现以添加 MCP 工具。

:::caution 自定义工具的权限检查
MCP 入口认证仍然生效，但 `MEMORANEXUS_API_MCP_ENABLED_TOOLS` 只限制内置工具，不限制扩展注册的工具。自定义工具需要自行检查调用者、目标记忆库和数据权限；直接访问数据库也不会自动继承内置工具的授权检查。
:::

```bash
MEMORANEXUS_API_MCP_EXTENSION=mypackage.mcp:MyMCPExtension
```

---

### LLMRequestExtension {#llmrequestextension}

为每次 LLM 调用决定使用哪个模型和哪些凭据。例如：

- **用客户自己的密钥计费。** 在模型前放置网关（LiteLLM proxy、Bifrost、OpenRouter、Portkey 等），为每个客户分配虚拟密钥，再使用对应密钥发送其记忆库的请求。
- **按记忆库或操作选择模型。** 例如某个库的 retain 用低成本模型，reflect 用能力更强的模型；也可以为不同客户选择不同提供方或云账号。

API 进程和 worker 每次进行 LLM 调用时，都会将所属租户 schema、记忆库和操作交给扩展，例如 retain、reflect、整理和心智模型刷新。扩展返回 `LLMRequestOverrides` 指定覆盖值，或返回 `None` 使用服务端自身配置的 LLM；抛出异常会拒绝调用。

```bash
MEMORANEXUS_API_LLM_REQUEST_EXTENSION=mypackage.llms:MyLLMs
```

返回值可包含：

| 字段 | 作用 |
| --- | --- |
| `llm` | 改用此处指定的 LLM，包括提供方、模型、基础 URL、密钥及其他单模型设置（`LLMMemberConfig`，格式与多模型链成员相同）。未设置的字段继承服务端全局 LLM 默认值，但不继承凭据，包括默认请求头、Vertex 服务账号、Codex home、LiteLLM router 配置；超时与重试继承对应操作的设置。 |
| `api_key` | 本次调用目标 LLM 的密钥，目标可以是服务端模型或 `llm` 指定的模型；当 `llm` 未自带密钥时，该值会补入。 |
| `headers` | 额外请求头，例如网关使用的客户 ID。 |

使用前应了解：

- **选择发生在服务端。** API 调用方不会直接提供这些覆盖值。如果扩展根据调用方可写的数据（如库配置或元数据）构造返回值，必须验证这些数据，避免用户借此指定端点或密钥。
- **不设置 `llm`、只覆盖凭据，不会新建连接池。** 密钥和请求头会应用到现有 SDK 客户端的单次调用副本，连接池仍共享。支持 OpenAI 兼容端点（`openai`、`groq`、`deepseek`、`openrouter`、`fireworks`、`lmstudio`、作为 `base_url` 配置的网关等）、`anthropic`，以及路由到需要密钥后端的 `litellm`（OpenAI、Anthropic、Azure、Gemini AI Studio、OpenRouter、LiteLLM proxy 等）。对其他提供方（`gemini`、`vertexai`、`ollama`、`bedrock`、`litellmrouter`、OAuth/CLI 提供方），若仅返回密钥或请求头，调用会被**拒绝**，不会悄悄使用服务端原有凭据。如需切换这些提供方的密钥，请返回完整 `llm`。服务端默认请求头如果包含返回值未覆盖的凭据头（如 `Authorization`、`x-api-key`、`x-portkey-api-key`），也会拒绝单独覆盖密钥，因为 SDK 否则会使用默认凭据。
- **模型链中的每个模型都会分别询问扩展。** 多模型链或每种操作使用不同提供方时，请先检查 `target.provider`，再分配仅适用于某个提供方的密钥。
- **安装此扩展时关闭 Reflect 提示词缓存。** Gemini 分步 reflect 缓存在扩展决定的调用之外，由服务端 LLM 创建。
- **完整 `llm` 返回值只构建一次并复用。** 每个进程最多缓存 64 个不同 LLM，最近最少使用的会被移除。用户量大且原打算为每个用户返回一个 LLM 时，宜使用网关和 `api_key`。
- **不支持批量 retain。** 此扩展与 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true` 同时启用会导致启动失败，因为批任务通过服务端 LLM 提交。
- **只影响 LLM 调用。** 向量嵌入和重排仍使用各自配置。
- **生命周期。** 记忆引擎初始化、首次 LLM 调用之前执行 `on_startup()`；引擎关闭时执行 `on_shutdown()`。
- **启动检查。** 启动连接检查使用服务端自身的 LLM。如果服务端没有可用密钥，例如网关未给服务端分配密钥，可设置 `MEMORANEXUS_API_SKIP_LLM_VERIFICATION=true`。

API 和每个 worker 都应加载相同扩展；没有加载扩展的 worker 会使用服务端 LLM 执行整理和刷新。

社区扩展 [`bank-llm-routing`](https://github.com/CalmBuilder/MemoraNexus/tree/main/memoranexus-extensions/bank-llm-routing) 根据配置中的库 ID 和操作模式路由，可作为该接口的实际示例。

---

### ModelCallExtension {#modelcallextension}

服务端每次模型调用结束时，无论成功还是失败，此扩展都收到一个 `ModelCall`，涵盖 LLM、向量嵌入、重排和决策模型调用。记录包含租户 schema、记忆库、操作及追踪信息、作用域、提供方与模型、输入/缓存/输出/思考 token、耗时、请求与响应，以及模型请求的工具调用。可以用它在 `llm_requests` 表之外记录每次调用的费用和内容，例如写入对象存储、数仓或可观测平台。

```bash
MEMORANEXUS_API_MODEL_CALL_EXTENSION=mypackage.calls:MyRecorder
```

使用前应了解：

- **`record()` 在调用路径上同步执行。** 这里只应缓冲数据，不能进行 I/O 或其他阻塞操作；发送应由后台任务完成。此方法抛出的异常不会使调用失败，只会被吞掉并以 DEBUG 级别记录，因此应自行捕获并报告错误。
- **生命周期。** 记忆引擎初始化、首次模型调用之前执行 `on_startup()`；worker 停止后引擎关闭时执行 `on_shutdown()`，可在此完整刷出缓冲区。
- **它能看到与 `llm_requests` 追踪相同的调用**，无论是否写入该表，并且在 API 和 worker 进程中均生效；请在两者加载扩展。
- **`input` 和 `output` 是调用内容**，包含提示词和记忆。保存这些数据时应按其实际内容妥善处理。
- **操作运行记录（可选）。** 重写 `record_operation(run)` 后，每次 retain、recall、reflect、整理或心智模型刷新结束时也会收到 `OperationRun`，无论操作从 HTTP、MCP 还是队列任务发起。其中包含运行总耗时、成功或错误、模型调用的次数/累计耗时/token、调用记忆存储的次数及累计耗时（在存储接口处测量）、引擎各阶段耗时，以及队列任务的 ID 和入队时间。同一次运行内每个 `ModelCall` 的 `operation_id` 是该运行 ID，可以关联两者；队列任务中的调用还在 `metadata["operation_id"]` 中包含后台操作 ID，即操作 API 和请求历史使用的 ID。嵌套运行（如心智模型刷新中的 reflect）有自己的记录，以 `parent_id` 关联父运行，并只统计自身数据。与 `record()` 一样，这里应先缓冲并立即返回。
- **`current_operation_id()`**（`memoranexus_api.operation_runs`）返回正在执行的运行 ID，记忆存储可用它为自身请求添加标记。

---

### 自定义 LLM 提供方 {#custom-llm-provider}

当内置提供方不能满足某个后端的协议时，可以使用自己的类作为 LLM。在任何需要填写提供方的位置使用类的导入路径：

```bash
MEMORANEXUS_API_LLM_PROVIDER=mypackage.llm:MyLLM          # every operation
MEMORANEXUS_API_RETAIN_LLM_PROVIDER=mypackage.llm:MyLLM   # or just one
```

包含 `:` 的值会被识别为 `package.module:ClassName`。全局和分操作设置、故障切换链，以及 `LLMRequestExtension` 选择的提供方均支持此格式，后者可用于按记忆库选择。该类必须继承 `LLMInterface`（`memoranexus_api.engine.llm_interface`），以关键字参数 `provider`、`api_key`、`base_url`、`model`、`reasoning_effort` 和 `timeout`（由 `LLMInterface.__init__` 保存），以及 `extra_body`、`default_headers` 构造。路径无法导入或类未继承 `LLMInterface` 时，服务启动失败。

需要实现：

- **`call(...) -> LLMCallResult`**：完成一次调用。提供 `response_format`（Pydantic 模型）时，除非设置 `skip_validation`，应将解析后的模型作为 `content` 返回。工具调用也通过 `call` 和响应 schema 实现，reflect 无需额外接口。
- **`verify_connection()`**：执行启动连接检查并在验证失败时抛出异常。启动检查会捕获异常并记录警告；**仅靠此异常不能阻止服务启动**，模型不可用时依赖模型的操作可能失败。
- **`cleanup()`**：关闭客户端。
- **批处理（可选）**：让 `supports_batch_api()` 返回 `True`，并实现 `submit_batch(requests: list[BatchRequest]) -> BatchSubmission`、`get_batch_status(batch_id) -> BatchStatus` 和 `retrieve_batch_results(batch_id) -> list[BatchResult]`；模型位于 `memoranexus_api.engine.response_models`。每个 `BatchRequest.body` 使用 OpenAI chat-completions 请求体。启用 `MEMORANEXUS_API_RETAIN_BATCH_ENABLED=true` 后，retain 会使用你的批处理 API。

如果只需调整内置提供方的某个细节，也可以继承它；给父类传递实际通信协议的提供方名称，因为配置中的 `provider` 是自定义类路径，而内置类不接受该路径：

```python
from typing import Any

from memoranexus_api.engine.providers.openai_compatible_llm import OpenAICompatibleLLM


class MyBatchHost(OpenAICompatibleLLM):
    def __init__(self, **kwargs: Any) -> None:
        kwargs["provider"] = "openai"
        super().__init__(**kwargs)
```

例如，某个 OpenAI 兼容批处理服务创建批任务时要求 `name` 且拒绝 `response_format`，就可以通过子类重写 `verify_connection` 和 `submit_batch`。

自定义提供方不强制要求 API 密钥；如果你的提供方需要，可在 `verify_connection` 中检查并报告。仓库内的 `tests/test_custom_llm_provider.py` 包含完整且经过测试的示例 `EchoProvider`。安装方式与其他扩展相同，见[部署自定义扩展](#deploying-custom-extensions)。

:::caution
`LLMInterface` 是公开的内部接口，次版本升级时也可能变化。请固定 MemoraNexus 版本，并在升级时检查更新日志。
:::

---

## 编写自定义扩展 {#writing-custom-extensions}

### 扩展基础 {#extension-basics}

扩展是通过环境变量加载的 Python 类：

```bash
# 仅展示配置格式；使用前请将 <TYPE> 替换为实际扩展类型。
# MEMORANEXUS_API_<TYPE>_EXTENSION=mypackage.module:MyExtensionClass
```

配置通过带前缀的环境变量传入：

```bash
# 仅展示配置格式；使用前请将 <TYPE> 替换为实际扩展类型。
# MEMORANEXUS_API_<TYPE>_SOME_CONFIG=value
# 扩展接收：{"some_config": "value"}
```

所有扩展均支持生命周期钩子：

- `on_startup()`：应用启动时调用。
- `on_shutdown()`：应用关闭时调用。

扩展可以访问 `ExtensionContext`，其中包括：

- `run_migration(schema)`：为指定 schema 运行数据库迁移。
- `get_memory_engine()`：获取 MemoryEngine 接口。

### 随扩展提供数据库迁移 {#shipping-your-own-database-migrations}

如果扩展需要持久化自己的状态，可返回其 Alembic revision 文件所在目录。这些迁移与 MemoraNexus 自身迁移在同一次运行中执行，使用相同的排序保证和 `alembic_version` 表：

```python
class MyExtension(TenantExtension):
    def alembic_version_locations(self) -> list[str]:
        return [str(Path(__file__).parent / "alembic" / "versions")]
```

目录中只放 revision 文件，不需要 `env.py`；schema 和连接由 MemoraNexus 自身配置。扩展迁移树与 MemoraNexus 的迁移树相互独立：第一个 revision 应设置 `down_revision = None`，并使用 `branch_labels` 标记扩展，便于运维人员通过 `alembic upgrade <label>@head` 指定分支。

不同独立分支之间没有默认顺序。如果某个 revision 依赖 MemoraNexus 的表先存在，必须显式声明依赖。这会安排执行顺序，但不会将 MemoraNexus 的 revision 设为父节点：

```python
depends_on = ("a1b2c3d4e5f6",)   # a MemoraNexus revision id
```

目录不存在时会记录警告并跳过，不会直接使迁移失败；这样配置有误的扩展不会使数据库完全无法迁移。

### 示例：基于 JWT 的自定义 TenantExtension {#example-custom-tenantextension-with-jwt}

:::warning 代码片段不完整，不能直接部署
下面片段用于展示认证流程。运行前还需从 `memoranexus_api.extensions` 导入 `RequestContext`，实现 `TenantExtension` 的抽象方法 `list_tenants()` 供 worker 发现租户，并设计、创建及迁移租户 schema。还应验证 JWT 签发方、受众、有效期和 `tenant_id` 到 schema 的映射，确保不可跨租户访问。具体安全策略须结合实际身份系统验证。
:::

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

`AuthenticationError` 接受可选的 `headers` 字典，该字典会随 HTTP 和 MCP 错误响应返回，适合返回 `WWW-Authenticate` 等自定义响应头：

```python
raise AuthenticationError(
    "Authorization required",
    headers={"WWW-Authenticate": 'Bearer realm="example"'},
)
```

### 读取额外请求头 {#reading-additional-request-headers}

`RequestContext.api_key` 提供从 `Authorization` 请求头提取的凭据：如果存在 `Bearer ` 前缀，会将其去掉，并去除凭据两端空白。如果要通过**其他**请求头认证，例如网关使用一个共享身份终止认证，并另行传递调用方身份，可以指定要透传的请求头：

```bash
MEMORANEXUS_API_EXTENSION_PASSTHROUGH_HEADERS=x-user-assertion
```

扩展可从 `context.extra_headers` 读取这些值，键名为小写：

```python
async def authenticate(self, context: RequestContext) -> TenantContext:
    assertion = context.extra_headers.get("x-user-assertion")
    if not assertion:
        raise AuthenticationError("x-user-assertion header required")

    user_id = verify_assertion(assertion)  # your verification
    return TenantContext(schema_name=f"tenant_{user_id}")
```

HTTP 和 MCP 传输均支持此功能；`OperationValidatorExtension` 的钩子也会收到相同的 `RequestContext`，因此验证器可以针对这里解析的身份实施规则。

只有在列表中声明、且请求实际包含的请求头才会透传。该变量默认未设置，因此不主动启用时，扩展不会收到这些额外请求头。

如果同名请求头**出现多次**，它不会透传，系统会记录警告。由于代理可能把可信值附加在客户端自带值之前或之后，无法安全选择副本；扩展会看到缺失值，而不是悄悄接收到可能被伪造的值。丢弃本身不会自动拒绝请求：扩展必须对缺少必需身份头的情况显式拒绝。请确保代理**替换**其注入的身份请求头，而不是追加。

:::caution 延迟执行的操作
`extra_headers` 描述当前正在处理的请求。稍后由后台 worker 执行的操作，例如排队的 retain、定时整理和心智模型刷新，没有原始请求，其 `RequestContext` 不包含这些请求头。请在请求时依据请求头授权，不要在响应之后继续执行的工作中依赖它。
:::

### 示例：自定义 HttpExtension {#example-custom-httpextension}

:::warning 代码片段不完整，且没有认证
运行前需导入 `MemoryEngine`。此示例仅展示路由结构，没有接入认证或租户授权；挂载扩展不会自动补上这些保护，请自行实现并验证后再用于实际接口。
:::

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

`get_router` 的路由可通过 `/ext/hello`、`/ext/custom/{bank_id}/action` 等路径访问；`get_root_router` 的路由挂载在应用根路径，例如 `/.well-known/my-metadata`。

### 示例：自定义 OperationValidatorExtension {#example-custom-operationvalidatorextension}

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
    # Early operation validation (optional)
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

`precheck` 是相应 HTTP 操作的前置检查，在业务处理前调用。它的 `PrecheckContext.content_length` 来自可解析的 `Content-Length` 请求头；缺失或无法解析时为 `None`。框架在解析依赖前可能已经读取请求体并解码 JSON，格式错误的 JSON 甚至可能在钩子运行前返回 `422`。因此不要依赖此钩子限制请求体接收或解析开销；完整的 `validate_*` 检查仍负责具体操作的限制。

#### 拒绝操作 {#rejecting-an-operation}

`ValidationResult.reject(reason, status_code=403)` 拒绝当前验证阶段。对同步 HTTP 操作或提交前验证，调用方通常收到该状态码和原因；MCP Retain 则返回含 `status: error` 和 `message` 的工具结果，而非将该状态码作为 HTTP 响应返回。后台任务开始后也可能再次验证并被拒绝，应查询操作的最终状态。心智模型候选检查发生在生成之后，拒绝不能撤销已经发生的模型调用或费用。

对于已进入操作计时的验证，拒绝可计入 `memoranexus.operation.total` 的 `success="rejected"`；`precheck` 在操作计时前拒绝时，不能保证这项计数会增加。验证器自身抛出异常的处理取决于钩子和执行方式：同步 HTTP 一般返回 `500`，MCP 工具可能返回错误结果，后台任务则需检查最终状态。请参阅[监控](/developer/monitoring)及下文操作后钩子的说明。

#### 记忆库访问检查 {#bank-access-checks}

读取记忆库任务状态时，校验器检查 `GET_OPERATION_STATUS`。从 v1.5.0 起，若请求带有 `include_payload=true`，还需通过 `GET_OPERATION_PAYLOAD`。任务内容可能包含用户提交的原文。使用操作白名单的扩展升级时，请仅为需要查看原文的调用方添加这项权限。仅查询进度的请求不受影响。

在 `validate_bank_write` 中，可通过 `ctx.caller_requested` 区分直接请求与后续工作。引擎在已获准的写入后自动排队整理记忆、维护图或向量索引时，此值为 `False`。

#### 控制记忆库列表的显示内容 {#showing-less-in-the-bank-list}

`bank_list_scope` 决定可列出的记忆库。返回每页结果前，`present_bank_list(ctx)` 可隐藏使命、统计等字段，保留原有条目和顺序。此钩子不处理知识库列表。

#### 反思时排除心智模型 {#reflecting-without-mental-models}

若心智模型可能包含调用方无权读取的内容，`validate_reflect` 可返回 `ValidationResult.accept_with(exclude_mental_models=True)`，排除心智模型和基于它们的知识页面。校验器不能取消请求方已指定的排除条件。

#### 删库后清理 {#bank-deletion-hook}

删除记忆库或知识库后，`on_bank_delete_complete(result)` 可清理扩展维护的外部状态。清空记忆并保留库时不会调用。清理失败会记录日志，删除仍成功。对已不存在的库重复删除会再次调用，请确保清理可重复执行。

#### 记忆整理操作钩子 {#memory-curation-hooks}

对记忆进行人工整理（`PATCH /v1/default/banks/{bank_id}/memories/{memory_id}`：编辑、失效或恢复）时，除了先执行的 `validate_bank_write` 访问检查，还有一对专用钩子：

- `validate_memory_update(ctx: MemoryUpdateContext)` 在操作前运行。上下文包含请求的 `text`（编辑时）、`state` 和 `edits_fields`。在此拒绝可阻止整理，返回的 `status_code` 会传给 HTTP 响应。
- `on_memory_update_complete(result: MemoryUpdateResult)` 在变更提交后运行。`result.action` 为 `edit`、`invalidate`、`revert` 或 `reason`；`result.reembedded_tokens` 是引擎重新进行向量嵌入的文本大小，单纯失效或只更新原因时为 0。编辑或恢复会重新嵌入该记忆并重新整理记忆库，因此如需按导入同等文本的标准计费，可使用这个值。

#### 知识库计量钩子 {#knowledge-bank-metering-hooks}

知识库有自己的操作后钩子，可像 `on_recall_complete` 计量召回一样计量知识库操作。它们默认均不执行任何工作，且采用尽力而为的方式：钩子抛出异常时记录错误，但操作仍然成功。

- `on_knowledge_bank_search_complete(result: KnowledgeBankSearchResult)` 在搜索返回后运行。`result.results_tokens` 表示返回文本段的 token 数，即追踪中的 `tokens_used`；无论是否要求返回追踪信息都会计数。`result.result_count` 是返回结果数。`result.reranked` 表示是否向知识库重排器发送了请求，可用于单独计量重排调用。搜索前，`validate_knowledge_bank_read` 在 `SEARCH_KNOWLEDGE_BANK` 操作中收到 `ctx.rerank`，表示搜索是否计划重排，即已配置重排器且请求未指定 `"enable_reranking": false`；其他读取操作中该值为 `None`。即使计划重排，没有内容可比较时也可能不实际发送请求。
- `on_knowledge_bank_ingest_complete(result: KnowledgeBankIngestResult)` 在 worker 每次提交一批文档后运行，`result.passages` 是已提交的文本段数。worker 没有原始请求上下文，调用方的 `tenant_id` / `api_key_id` 在入队时记录并放在结果中。
- `on_knowledge_bank_delete_complete(result: KnowledgeBankDeleteResult)` 在删除文档（包括由它拆出的文本段）或整个知识库后运行，`result.passages` 是删除的文本段数。

#### 检查心智模型的新文档 {#checking-a-mental-models-new-document}

`validate_mental_model_candidate(ctx: MentalModelCandidateContext)` 在刷新（全量或增量）生成新文档之后、替换已存文档之前运行。`ctx.candidate_content` 是即将保存的完整 Markdown；`ctx.current_content`、`ctx.max_tokens`、`ctx.refresh_mode` 和 `ctx.candidate_structured` 可以用于与读者当前看到的页面比较。可用它实施无法只靠模型保证的规则，如严格长度上限或“不允许重复章节”。

- **接受**：按原样保存文档。
- **拒绝**：已存文档、结构化视图和水位线都保持不变。操作以 `refresh_failed_candidate_rejected` 结束，失败原因是 `candidate_rejected`；拒绝原因进入模型历史，自动刷新会暂停，直到一次显式刷新成功。
- 默认拒绝是最终结果：worker 不会再次执行该刷新，因为相同输入往往会产生同类文档。
- 如果想再生成一稿，可返回 `ValidationResult.reject(reason, retry=True)`。系统立即生成一份新的完整文档，将 `reason` 加入提示词以指导修正，并再次调用钩子。`ctx.attempt` 表示当前草稿编号，初稿为 0；`ctx.previous_rejections` 包含之前的拒绝原因。重新生成 3 次之后，无论 `retry` 如何设置，再次拒绝都为最终结果。

如果钩子自身抛出异常，也不会保存文档。试运行不会调用该钩子。

#### 记忆审查钩子 {#memory-review-hooks}

两个可选钩子可在写入前检查内容，并删除条目或更改标签。按条目顺序为每一项返回一个 `MemoryReview(keep=True, tags=None)`，或返回 `None` 保留全部原样。`tags=None` 保留条目的原有标签；列表会替换原标签；`tags=[]` 则以无标签状态保存。注意，无标签记忆会匹配非严格标签过滤（`any`、`all`），清空标签可能扩大可见范围。钩子不能修改文本。

- `filter_retain_facts(ctx: RetainFactsContext)` 在 retain 提取记忆后、向量嵌入和存储之前运行。`ctx.facts` 包含每条记忆的 `text`、`fact_type`、`tags` 和 `entities`，`ctx.document_id` 指明文档。大文档分批提取，一次 retain 可能多次调用此钩子。再次写入同一文档时，未变文本块原有的记忆会保留，不再经过该钩子，也保留钩子之前赋予的标签。如果本次 retain 修改文档标签，这些记忆仅失去文档删除的标签，并获得文档新增的标签；直接更新文档标签时也遵循相同规则。提取试运行不调用验证器钩子，因此预览仍会列出此钩子正式执行时会丢弃的记忆。
- `filter_consolidation_actions(ctx: ConsolidationActionsContext)` 在一批整理决定要写入哪些观察结果之后、实际应用之前运行。每个 `ReviewedConsolidationAction` 是 `create` 或 `update`（更新 `observation_id`），包含 `text`、`tags` 和 `source_memory_ids`。更新操作会将其标签加入观察结果现有标签。`merge_into` 表示该写入将并入已有的近似重复观察结果；合并时保留该观察结果原有标签，所以新标签不会生效，但丢弃此操作仍可阻止合并。被丢弃操作的源记忆仍会被标记为已整理。

:::warning 示例仅展示单个钩子
下面只是方法示意：实际类还必须实现 `validate_retain`、`validate_recall`、`validate_reflect` 等抽象方法，并导入示例中所用类型。按关键词过滤提取的事实不能保证清除原始文档或所有敏感内容。
:::

```python
class DropPasswords(OperationValidatorExtension):
    async def filter_retain_facts(self, ctx: RetainFactsContext):
        return [MemoryReview(keep="password" not in f.text.lower()) for f in ctx.facts]
```

#### 传输归档导入钩子 {#transfer-archive-import-hooks}

导入传输归档（文档导入或整个记忆库恢复）会将预先提取的事实带入记忆库，不再执行事实提取：

- `validate_import(ctx: ImportContext)` 在提交时、归档保存或入队前运行。`ctx.documents` 列出归档中的文档（`ImportArchiveDocument` 的 `document_id` 和原始 `content`），验证器可据此估算导入量并检查配额或成本。拒绝会直接返回给调用方；默认接受。
- 每个导入文档随后都会通过 `on_retain_complete` 报告，且 `result.source == RetainSource.IMPORT`，LLM token 计数和 `processed_content_tokens` 均为 0。可使用 `source` 区分导入与重新写入时所有文本块均被去重的情况；后者的 `processed_content_tokens` 也为 0，而普通 retain 报告 `RetainSource.RETAIN`。前一种去重情况也可表示为 `processed_content_tokens=0`。

在同一实例内克隆记忆库不属于导入：它不经过 `validate_import`，也不会通过 `on_retain_complete` 报告。

#### 将调用方限制在标签范围内 {#confining-a-caller-to-a-tag-scope}

多人共用一个记忆库、并通过标签区分各自可见内容时，`resolve_tag_scope` 可以为调用方的所有操作固定一个标签过滤范围。返回调用方可访问的数据必须满足的标签组，各组之间按 AND 组合；返回 `None` 表示不限制：

:::warning 先建立可信身份
下面两段 `TeamScopes` 仅展示方法，应合并进同一个实现类，并实现 `validate_retain`、`validate_recall`、`validate_reflect` 抽象方法。`api_key_id` 默认为 `None`，内置 API key 扩展不会填充它；部署时必须由可信认证逻辑设置可区分调用方的身份，并在缺失或无法验证时拒绝，不能让不同调用方共用 `user:None`。
:::

```python
from memoranexus_api.engine.search.tags import TagGroupLeaf
from memoranexus_api.extensions import OperationValidatorExtension, TagScopeContext


class TeamScopes(OperationValidatorExtension):
    async def resolve_tag_scope(self, ctx: TagScopeContext):
        user = ctx.request_context.api_key_id  # or whatever your tenant extension resolved
        # Dan reads his own memories plus the shared team rules.
        return [TagGroupLeaf(tags=[f"user:{user}", "kind:rule"], match="any_strict")]
```

引擎将该范围与调用方自行发送的过滤条件组合，所以调用方可以缩小但不能扩大可见范围：

- **带过滤条件的读取**：recall、reflect（以及它运行的每个工具）、记忆/文档/心智模型列表、观察结果范围、标签列表、记忆图、时间序列、实体及实体图，以及页面树、搜索和导出，只能看到范围内的记录。实体数量依据可见记忆重新统计。
- **按 ID 读写**：记忆、文档及其文本块、心智模型或页面如果在范围之外，返回 `404`。retain 如果指定范围外的已有文档，会被拒绝（`403`），因为替换或追加会影响其他人的文本。
- **源文本遵循文档范围。** 一条记忆可能因自身标签可见，例如从某人的私人笔记中提取出 `kind:rule` 事实，但该笔记本身不可见。只有*文档*标签通过过滤时才返回其文本块和文档文本。无论是否启用扩展，这都适用于所有带标签过滤的 recall 和 reflect。
- **心智模型和页面**由受范围限制的调用方创建或更新时，必须带有范围内的标签，否则返回 `403`，因为调用方不能创建自己无法看到的内容。它们还会将范围记录在触发配置（`scope_tag_groups`）中，后续每次刷新都将该范围与模型自己的过滤条件按 AND 组合，从而不能基于创建者不可读的记忆生成内容。后台刷新本身不带调用方范围，依赖已记录的范围；该范围只能缩小模型输入，且不能通过 API 编辑。如需移除，必须重新创建模型。

请使用 `_strict` 匹配模式：非严格模式也允许无标签记录，而无标签心智模型会使用整个记忆库的内容构建。

**写入是独立的权限。** 调用方能够读取共享范围，不代表能够修改它。`resolve_write_tag_scope` 返回调用方允许写入的标签，采用 shell 风格的匹配模式，例如 `user:dan`、`project:*`；返回 `None` 表示不限制，这是默认行为：

```python
class TeamScopes(OperationValidatorExtension):
    async def resolve_write_tag_scope(self, ctx: TagScopeContext):
        user = ctx.request_context.api_key_id
        # Everyone writes their own memories; only Kate writes the team rules.
        return [f"user:{user}", "kind:rule"] if user == "kate" else [f"user:{user}"]
```

写入范围中的 `!` 表示排除，优先于允许规则。例如 `["project:*", "!project:legal"]` 允许项目标签，但禁止修改带有 `project:legal` 的对象。只有排除规则时，其他标签和无标签对象都可写，整库操作仍受限。

存在允许模式时，调用方写入或修改的任何对象，其每个标签都必须匹配其中一个允许模式，否则写入以 `403` 拒绝；如果调用方连对象都不能读取，仍返回 `404`。无标签对象属于所有人，因此写入受限的调用方不能创建或修改无标签对象。覆盖范围包括：

- **retain**（文本和文件）：各条目的标签、批次 `document_tags`，以及 retain 策略中 [实体标签](./api/memory-banks#entity-labels)设置 `tag: true` 后可能添加的全部标签（每个允许值为 `key:value`，开放词表为 `key:*`），还有显式 `observation_scopes`（`"shared"` 会写入无标签观察结果）。这些在提取之前检查，因此被拒绝的 retain 不会产生 LLM 调用费用。
- **记忆和文档**：编辑、失效或清除记忆的观察结果；更新文档（包括新标签）、重新处理或删除文档。
- **心智模型和页面**：创建时的标签，更新、刷新、清除或删除，以及重命名、移动或删除页面节点，包括其下每个页面和移动目标文件夹下的页面。
- **指令**：创建、更新或删除指令。无标签指令影响所有人的 reflect，因此受写入范围限制的调用方不能创建无标签指令。

指令的读取遵循 reflect 使用指令的规则：无标签指令对所有人适用；带标签指令仅在调用方读取范围内适用。

整库操作不管标签都会涉及所有记忆，因此带读取范围或写入范围的调用方均不能执行，返回 `403`：包括导出、克隆和导入，清除整库记忆或观察结果，删除记忆库，修改或重置其配置、使命或性格，以及按请求运行整理或重试失败的整理。引擎在受范围限制的调用方自己写入后排队的整理仍会执行。操作状态不会向受范围限制的调用方返回原始任务负载。

整库读取默认也会被拒绝。通过 `validate_bank_read` 后，扩展可以针对统计（`GET_BANK_STATS`）、操作列表（`LIST_OPERATIONS`）和 Webhook 设置（`LIST_WEBHOOKS`）在 `allows_bank_wide_read(ctx)` 中单独返回 `True`。操作列表可能包含文档 ID 与错误信息，但不包含任务原文。审计日志、模型请求日志和 Webhook 投递记录不能通过此钩子开放。

#### 延迟执行操作 {#deferring-an-operation}

除了 `accept` 和 `reject`，`validate_*` 钩子也可以抛出 `DeferOperation`，要求 worker 将操作重新排队到未来某个时间。这适合处理背压，例如上游限流、配额时间窗口尚未开始或依赖正在预热。它不同于重试，不增加 `retry_count`，也不写入 `error_message`。worker 将 `next_retry_at` 设为给定的 `exec_date`，在此之前领取任务的查询看不到该任务。

:::note
下面仅展示延迟钩子；实际扩展类还必须实现 `validate_recall` 和 `validate_reflect` 抽象方法，并提供自己的配额检查实现。
:::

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

`DeferOperation` **仅适用于 worker**：不要在同步 HTTP 请求路径的 `validate_recall` 或 `validate_reflect` 中抛出，因为那里没有队列可供延迟，结果会表现为 500。

在 worker 内，`ctx.request_context.operation_id` 是正在运行的操作 ID；同步请求中为 `None`，合并到一次执行中的 retain 使用主操作 ID。如果钩子判定操作根本不应运行，可以通过 `self.context.get_memory_engine().cancel_operation(...)` 取消，再抛出 `DeferOperation`；记录保持为 `cancelled`，不会记为失败。

### 示例：自定义 MCPExtension {#example-custom-mcpextension}

```python
from fastmcp import FastMCP
from memoranexus_api.extensions import MCPExtension
from memoranexus_api.engine import MemoryEngine

class MyMCPExtension(MCPExtension):
    def register_tools(self, mcp: FastMCP, memory: MemoryEngine) -> None:
        @mcp.tool()
        async def custom_search(query: str) -> str:
            """Custom MCP tool for specialized search."""
            # Access memory engine for operations
            pool = await memory._get_pool()
            # ... custom logic
            return f"Results for: {query}"
```

### 示例：自定义 LLMRequestExtension {#example-custom-llmrequestextension}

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

每次 LLM 调用都会运行 `resolve`，因此应缓存耗时资源。记忆库 ID 只在各租户 schema 内唯一；多租户部署必须同时使用 `target.schema` 作为键，否则一个租户可以创建与其他租户同名的库，导致请求计入其他租户的密钥。`LLMRequestOverrides` 不会在 `repr` 中输出 LLM 和密钥；你自己的日志也应避免记录它们。

---

### 示例：自定义 ModelCallExtension {#example-custom-modelcallextension}

```python
import asyncio

from memoranexus_api.extensions import ModelCall, ModelCallExtension


class JsonlFileRecorder(ModelCallExtension):
    """Appends every model call to a JSONL file, written once a second off the call path."""

    def __init__(self, config: dict[str, str]) -> None:
        super().__init__(config)
        self.path = config.get("path", "model_calls.jsonl")
        self.buffer: list[str] = []
        self.task: asyncio.Task | None = None

    def record(self, call: ModelCall) -> None:
        self.buffer.append(call.model_dump_json())  # buffer only

    async def on_startup(self) -> None:
        self.task = asyncio.create_task(self._flush_forever())

    async def on_shutdown(self) -> None:
        if self.task:
            self.task.cancel()
        self._flush()

    async def _flush_forever(self) -> None:
        while True:
            await asyncio.sleep(1)
            self._flush()

    def _flush(self) -> None:
        lines, self.buffer = self.buffer, []
        if lines:
            with open(self.path, "a") as f:
                f.write("\n".join(lines) + "\n")
```

API 和每个 worker 中的调用都可能由各自的事件循环记录，因此生产环境的记录器应使用 `threading.Lock` 保护缓冲区，并在自己的任务中写入。

---

## 部署自定义扩展 {#deploying-custom-extensions}

### 使用 Docker {#with-docker}

镜像不包含自定义扩展。可以基于 MemoraNexus 构建镜像，安装扩展依赖并复制扩展。请显式安装到镜像的虚拟环境：该环境由 `uv sync` 创建，本身不包含 `pip`，直接运行 `pip install` 可能装到服务无法访问的位置。

```dockerfile
FROM memoranexus:local

RUN uv pip install --python /app/api/.venv/bin/python --no-cache \
      'PyJWT[crypto]>=2.12.0' 'httpx>=0.27.0'

COPY my_extension /app/extensions/my_extension
ENV PYTHONPATH=/app/extensions

# Fail the build, not the first request, if it isn't importable.
RUN /app/api/.venv/bin/python -c "import my_extension"
```

然后让服务使用该镜像，并通过环境变量传入扩展配置。API 和 worker 容器应使用相同扩展配置；worker 需要租户扩展来枚举后台整理所需的 schema。

完整步骤见[扩展注册表 README](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-extensions/README.md#docker-packaging)。

### 裸机部署 {#bare-metal}

在与 MemoraNexus 相同的 Python 环境中安装扩展包：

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

## 贡献扩展 {#contributing-extensions}

如果你开发的扩展能解决常见需求，例如：

- 身份认证提供方（OAuth、SAML、API 网关）。
- 限流或配额管理。
- 审计日志集成。
- 指标导出器（Datadog、New Relic 等）。
- 特定平台的自定义 HTTP 接口。

可以[提交功能请求](https://github.com/CalmBuilder/MemoraNexus/issues/new?template=feature_request.yml)，附上你的仓库链接，以便将它列入[扩展注册表](https://github.com/CalmBuilder/MemoraNexus/blob/main/memoranexus-extensions/README.md)。MemoraNexus 不接受团队外部提交的 pull request，注册表条目由团队添加。该 README 包含扩展目录结构、开发流程和 Docker 打包说明。

扩展放在服务外部，是为了避免安装 MemoraNexus 时连带安装各供应商的客户端库，也使扩展可以独立于 MemoraNexus 发布。只有不增加依赖、且对任何部署都有用的扩展（`ApiKeyTenantExtension`、`MemoryDefenseRegexExtension`）保留在 `memoranexus_api.extensions.builtin`。
