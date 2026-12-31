---
sidebar_position: 95
---

# 记忆防护 {#memory-defense}

使用默认正则扩展时，记忆防护（Memory Defense）可以在 Retain 提取事实之前检查内容文本中的部分凭据和个人信息。也可以配置自定义扩展，其行为可能不同。命中时，可将匹配内容替换为 `[REDACTED:type]` 标记，或阻止该内容项写入。策略按记忆库配置，默认关闭。

:::caution 识别范围有限
内置规则只能识别符合特定格式的内容，不保证发现所有密钥或个人信息；它扫描的是 Retain 的内容文本，不能推断元数据、标签或上传文件原件也经过相同处理。规则可能误报或漏报，请结合权限控制、数据管理和其他检测措施使用。历史内容不会自动重新扫描。
:::

## 工作方式 {#how-it-works}

使用默认正则扩展时，启用策略并将 `sensitive_data` 规则设为 `redact` 或 `block`，才会在提取事实前检查提交的 Retain 内容项。规则缺失或设为 `allow` 时，该扩展对内容项返回允许结果。`redact` 命中后会将匹配部分替换为例如 `[REDACTED:github_token]` 的标记。自定义扩展的行为可能不同；超大文档的例外见下方说明。

新增或修改策略不会自动重新扫描已有记录。后续重新写入或追加仍可能修改已有文档，操作前应核对文档 ID 和更新方式。

## 配置记忆防护 {#configuring-memory-defense}

在记忆库配置字段 `memory_defense` 中设置，可在创建库时提供，也可之后调用 `PATCH /v1/{tenant}/banks/{bank_id}/config` 更新。

内置 `sensitive_data` 检测器支持：

- **`redact`**：将匹配部分替换为 `[REDACTED:type]` 后继续处理。
- **`block`**：从当前处理批次中跳过命中的内容项。同步批次内的内容项全部被阻止时返回 HTTP `422`；其他批次可能已处理。异步请求还应查询操作状态并核查已存数据。
- **`allow`**：默认扩展对内容项返回允许结果；超大文档的例外见下方说明。

最小策略示例：

```json
{
  "memory_defense": {
    "enabled": true,
    "rules": [
      { "on": "sensitive_data", "action": "redact" }
    ]
  }
}
```

对于上述示例，默认正则扩展会使用下述内置规则检查提交的 Retain 内容。选择 `block` 时，部分内容项被阻止不会自动阻止同一批次中其余未命中的项。

:::caution 超大文档和自定义扩展
超大输入可能拆成多个处理批次。后续批次被阻止，不能保证此前批次没有处理或提交。当前实现中，使用内置的 `MemoryDefenseRegexExtension` 本身（不含自定义子类）且 `sensitive_data` 为 `allow` 时，会跳过超大文档完整正文的这一步正则处理。使用自定义扩展或子类时，只要该规则已启用，完整正文辅助函数仍可能独立于扩展的内容项判断执行内置正则处理，包括动作是 `allow` 的情况。正文可能因此变化，却没有相应的内容项命中事件。请在隔离环境验证实际行为及已存数据，不要仅依靠此功能保护敏感信息。
:::

### 跳过个别规则 {#skipping-individual-patterns}

部分规则可能误报，例如前缀和长度与银行卡号相符且通过 Luhn 校验的长数字 ID 可能被识别为银行卡号。可在规则中使用 `exclude` 列出需要跳过的[规则标签](#patterns-covered)，其他规则继续执行：

```json
{ "on": "sensitive_data", "action": "redact", "exclude": ["credit_card", "ssn_us"] }
```

未知标签会被拒绝并返回 HTTP `422`。

:::note 已有记忆不会自动重新扫描
启用或修改策略只影响后续 Retain。如果库中已有未处理内容，需要重新导入受影响内容或手动删除；重新导入时请先评估文档 ID、覆盖行为和数据备份。
:::

### 默认关闭 {#disabled-by-default}

默认解析出的 `memory_defense` 值没有启用策略。使用默认正则扩展时，策略缺失、`enabled: false` 或没有 `sensitive_data` 规则，表示该扩展不会检查内容项。自定义扩展可能支持其他检测器，行为可能不同。要停用当前库的策略，可将 `enabled` 设为 `false` 或移除策略；同时请留意上文的超大文档限制。

## 通知 {#notifications}

当内容项被脱敏或阻止时，系统会尝试为已订阅的 Webhook 排队发送 [`memory_defense.triggered`](/developer/api/webhooks#memory_defensetriggered) 事件。事件包含处理动作；`document_id`、`matched_types` 等字段可能缺省。处理结果为允许的内容项不会触发该事件。排队或后续投递都可能失败，应监控投递失败，不要把 Webhook 当成保证完整的审计记录。

对该记忆库和该动作启用[审计日志](/developer/configuration#audit-logging)后，系统也会异步尝试记录 `memory_defense` 条目。记录可能失败或丢失，不能保证形成完整审计链。

## 覆盖的规则 {#patterns-covered}

当前内置检测器有 46 个规则标签，覆盖以下类型。示例只表示识别格式，并不代表能识别所有同类内容；部分检测还有长度、上下文或校验条件。

### AI 与 LLM 服务商 {#ai-and-llm-providers}

| 标签 | 检测示例 |
| --- | --- |
| `anthropic_key` | `sk-ant-...` |
| `openai_key`、`openai_project_key`、`openai_admin_key` | `sk-...`、`sk-proj-...`、`sk-admin-...` |
| `google_api_key` | `AIza...`，共 39 字符 |
| `google_oauth_token` | `ya29.<token>` |
| `xai_key` | `xai-...` |
| `groq_key` | `gsk_...` |
| `memoranexus_key` | 历史导入数据中的 `hsk_...` 格式；这不表示当前项目提供云服务或新发放该类密钥 |
| `huggingface_token` | `hf_...` |
| `replicate_token` | `r8_...` |
| `perplexity_key` | `pplx-...` |
| `databricks_token` | `dapi<hex32>` |

### 云服务商 {#cloud-providers}

| 标签 | 检测示例 |
| --- | --- |
| `aws_access_key` | `AKIA<16>` |
| `aws_session_token` | `ASIA<16>` |
| `aws_secret_key` | 带 AWS secret access key 字段名的凭据赋值 |
| `digitalocean_token` | `dop_v1_<hex64>` |

### 源代码托管与 CI {#source-control-and-ci}

| 标签 | 检测示例 |
| --- | --- |
| `github_fg_pat` | `github_pat_...` |
| `github_token` | `ghp_<36>` |
| `github_app_token` | `ghs_<36>` |
| `github_user_token` | `ghu_<36>` |
| `github_refresh` | `ghr_<36>` |
| `github_oauth` | `gho_<36>` |
| `gitlab_pat` | `glpat-...` |
| `npm_token` | `npm_...` |
| `pypi_token` | `pypi-AgEIcHlwaS5vcmc...` |

### 支付服务 {#payment-processors}

| 标签 | 检测示例 |
| --- | --- |
| `stripe_secret` | `sk_live_...`、`sk_test_...` |
| `stripe_restricted` | `rk_live_...`、`rk_test_...` |
| `square_token` | `sq0...` |
| `braintree_token` | `access_token$production$...` |

### 通讯与邮件 {#communications-and-email}

| 标签 | 检测示例 |
| --- | --- |
| `slack_token` | `xoxb-`、`xoxp-`、`xoxa-`、`xoxr-` |
| `slack_webhook` | `https://hooks.slack.com/services/...` |
| `twilio_api_key` | `SK<hex32>` |
| `twilio_account_sid` | `AC<hex32>` |
| `sendgrid_key` | `SG.<22>.<43>` |
| `mailgun_key` | `key-<32>` |
| `discord_bot` | `<MNO><23>.<6>.<27>` |
| `telegram_bot` | `<8-10 digits>:<35>` |

### 电商 {#commerce}

| 标签 | 检测示例 |
| --- | --- |
| `shopify_token` | `shpat_<hex32>` |

### 数据库连接字符串 {#database-connection-strings}

| 标签 | 检测示例 |
| --- | --- |
| `db_url_postgres` | `postgres://user:pass@host` 或 `postgresql://...` |
| `db_url_mysql` | `mysql://user:pass@host` |
| `db_url_mongodb` | `mongodb://user:pass@host` 或 `mongodb+srv://...` |

### 私钥与 JWT {#private-keys-jwts-and-generic-credentials}

| 标签 | 检测示例 |
| --- | --- |
| `private_key_pem` | 当前实现只识别 PEM 私钥的 `-----BEGIN ... PRIVATE KEY-----` 标记，**不会保证移除后续正文或 END 标记**。不要依赖它完整脱敏私钥。 |
| `jwt` | `eyJ<header>.eyJ<payload>.<signature>` |

### 个人信息（默认规则偏向美国格式） {#pii-us-defaults}

| 标签 | 检测示例 |
| --- | --- |
| `credit_card` | 13–16 位数字，可用空格或连字符分隔，前缀和长度须匹配支持的卡号规则，并通过 Luhn 校验 |
| `ssn_us` | 类似 `123-45-6789` 的美国社会保障号码格式 |
