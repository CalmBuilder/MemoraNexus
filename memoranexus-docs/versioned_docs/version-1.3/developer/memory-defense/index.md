---
sidebar_position: 95
---

# Memory Defense

:::caution Historical version
This is a historical documentation page. Corrections and operational cautions below were checked against the current source; do not assume this historical release contains current fixes or behaves the same way. Verify detection, configuration and delivery behavior against the version you operate.
:::

With the default regex extension, Memory Defense can screen Retain content with built-in patterns for selected secrets and personal data. A custom extension can replace the default and have different behavior. A bank policy can redact a match with a `[REDACTED:type]` marker or block the affected item before fact extraction. It is configured per bank and disabled by default. The rules are format-specific, can miss data, and screen retain content text; do not assume metadata, tags, or uploaded file bytes receive the same screening.

## How it works

Memory Defense is opt-in per bank. With the default regex extension, an enabled policy whose `sensitive_data` rule uses `redact` or `block` checks each submitted Retain content item before extraction. If the rule is missing or uses `allow`, that extension returns an allow decision for the item. Under `redact`, a match is replaced with a marker such as `[REDACTED:github_token]`. Custom extensions may behave differently; see the large-document limitation below.

For a matched substring under the built-in `redact` rule, the processed text is used for extraction and document-body storage. This does not guarantee detection or removal of secrets outside the matched patterns; use additional controls and avoid submitting sensitive material unnecessarily.

Enabling or changing a policy does not automatically rescan existing records. A later Retain, re-ingestion or append can modify an existing document; check its ID and update behavior before writing.

## Configuring Memory Defense

Memory Defense is configured per bank via the bank's `memory_defense` config field. You can set the policy at bank creation time or update it later via `PATCH /v1/{tenant}/banks/{bank_id}/config`.

The built-in `sensitive_data` rule supports the following actions:

- **`redact`** — replace each matched secret with a `[REDACTED:type]` marker and store the scrubbed memory.
- **`block`** — drop a matching item from the current processing batch. A synchronous batch whose items are all blocked returns `422`; other batches may already have been processed. For asynchronous requests, inspect the operation status and stored data.
- **`allow`** — the default extension returns an allow decision for the item; see the large-document exception below.

A minimal policy:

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

For this example, the default regex extension checks submitted Retain content with the built-in patterns documented below.

:::caution Large documents and custom extensions
Large inputs can be split into processing batches. Blocking a later batch does not guarantee that earlier batches were not processed or committed. In the current implementation, the built-in `MemoryDefenseRegexExtension` itself (not a subclass) skips the oversized-document full-body regex preprocessing when `sensitive_data` uses `allow`. With a custom extension or subclass, the full-body helper can still apply the built-in regex when this rule is enabled, including with `allow`, independently of that extension's item-level decisions. The body may therefore change without a corresponding item-level event. Validate the actual behavior and stored data in an isolated environment, and do not rely on this feature as the only protection.
:::

### Skipping individual patterns

Some patterns can catch data you want to keep. For example, `credit_card` also matches long numeric IDs that happen to pass the card checksum. Add an `exclude` list of [pattern labels](#patterns-covered) to the rule, and those patterns are skipped while all the others still run:

```json
{ "on": "sensitive_data", "action": "redact", "exclude": ["credit_card", "ssn_us"] }
```

An unknown label is rejected with `422`.

:::note Existing memories are not retroactively scanned
Enabling Memory Defense does not automatically rescan existing records. To address existing unredacted content, re-ingest or remove the affected content only after reviewing backups, document IDs and replacement behavior; later writes and appends can modify an existing document.
:::

### Disabled by default

The default resolved `memory_defense` value has no enabled policy. With the default regex extension, a missing or disabled policy, or the absence of a `sensitive_data` rule, means item content is not screened by that extension. A custom extension can support other detectors and behave differently. To disable a bank policy, set `enabled: false` or remove it; also see the large-document limitation above.

## Notifications

When an item is redacted or blocked, MemoraNexus attempts to queue a [`memory_defense.triggered` webhook](/1.3/developer/api/webhooks#memory_defensetriggered) for subscribed webhooks. The payload includes the action; fields such as `document_id` and `matched_types` can be absent. Items with an allow decision do not trigger this event. Queueing or later delivery may fail, so monitor delivery failures and do not treat the webhook as a guaranteed audit record.

When [audit logging](/1.3/developer/configuration#audit-logging) is enabled for the bank and this action, the system also attempts to record a `memory_defense` entry asynchronously. That recording can fail or be lost; do not rely on it as a guaranteed complete audit trail.

## Patterns covered

The historical page listed the examples below. The current source was used to correct descriptions; the exact labels and matching rules depend on the version in use. The examples do not cover every secret or item of personal data.

### AI and LLM providers

| Label | Catches |
|---|---|
| `anthropic_key` | `sk-ant-...` |
| `openai_key`, `openai_project_key`, `openai_admin_key` | `sk-...`, `sk-proj-...`, `sk-admin-...` |
| `google_api_key` | `AIza...` (39 chars) |
| `google_oauth_token` | `ya29.<token>` |
| `xai_key` | `xai-...` |
| `groq_key` | `gsk_...` |
| `huggingface_token` | `hf_...` |
| `replicate_token` | `r8_...` |
| `perplexity_key` | `pplx-...` |
| `databricks_token` | `dapi<hex32>` |

### Cloud providers

| Label | Catches |
|---|---|
| `aws_access_key` | `AKIA<16>` |
| `aws_session_token` | `ASIA<16>` |
| `digitalocean_token` | `dop_v1_<hex64>` |

### Source control and CI

| Label | Catches |
|---|---|
| `github_fg_pat` | `github_pat_...` |
| `github_token` | `ghp_<36>` |
| `github_app_token` | `ghs_<36>` |
| `github_user_token` | `ghu_<36>` |
| `github_refresh` | `ghr_<36>` |
| `github_oauth` | `gho_<36>` |
| `gitlab_pat` | `glpat-...` |
| `npm_token` | `npm_...` |
| `pypi_token` | `pypi-AgEIcHlwaS5vcmc...` |

### Payment processors

| Label | Catches |
|---|---|
| `stripe_secret` | `sk_live_...`, `sk_test_...` |
| `stripe_restricted` | `rk_live_...`, `rk_test_...` |
| `square_token` | `sq0...` |
| `braintree_token` | `access_token$production$...` |

### Communications and email

| Label | Catches |
|---|---|
| `slack_token` | `xoxb-`, `xoxp-`, `xoxa-`, `xoxr-` |
| `slack_webhook` | `https://hooks.slack.com/services/...` |
| `twilio_api_key` | `SK<hex32>` |
| `twilio_account_sid` | `AC<hex32>` |
| `sendgrid_key` | `SG.<22>.<43>` |
| `mailgun_key` | `key-<32>` |
| `discord_bot` | `<MNO><23>.<6>.<27>` |
| `telegram_bot` | `<8-10 digits>:<35>` |

### Commerce

| Label | Catches |
|---|---|
| `shopify_token` | `shpat_<hex32>` |

### Database connection strings

| Label | Catches |
|---|---|
| `db_url_postgres` | `postgres://user:pass@host` or `postgresql://...` |
| `db_url_mysql` | `mysql://user:pass@host` |
| `db_url_mongodb` | `mongodb://user:pass@host` or `mongodb+srv://...` |

### Private keys, JWTs, and generic credentials

| Label | Catches |
|---|---|
| `private_key_pem` | Only the `-----BEGIN ... PRIVATE KEY-----` marker is matched by the current rule; the PEM body and END marker are not guaranteed to be removed |
| `jwt` | `eyJ<header>.eyJ<payload>.<signature>` |

### PII (US defaults)

| Label | Catches |
|---|---|
| `credit_card` | 13 to 16 digits with regular separators, subject to Luhn validation |
| `ssn_us` | `123-45-6789` shape |
