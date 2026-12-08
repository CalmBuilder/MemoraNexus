
# Webhooks

MemoraNexus can queue notifications to a configured HTTP endpoint for subscribed events. POST is the default; delivery is asynchronous and can be delayed or fail. Current configuration also permits GET, but GET sends no body even though the sender signs the internal payload; use POST for body-signature verification.

## Delivery and Retries

Webhooks can be configured globally or for a bank and must be enabled and subscribed to matching events. Registration is a write and may create the target bank if permitted; check the exact bank, caller identity and server-side authorization. Use an isolated endpoint with test data. Bank IDs and tags are not authorization. The worker uses the following retry schedule for applicable delivery failures:

| Attempt | Delay after failure |
|---------|---------------------|
| 1 | 5 seconds |
| 2 | 5 minutes |
| 3 | 30 minutes |
| 4 | 2 hours |
| 5 | 5 hours |
| 6 | Permanent failure |

A non-2xx response or a timeout (default 30 seconds) is treated as a failed attempt. After six failed attempts, the delivery is marked failed. Some errors, including disallowed destination URLs, fail without this retry schedule; a stopped worker cannot deliver. Current URL checks block private, loopback and link-local destinations unless explicitly allowlisted. Only permit a trusted destination after reviewing the network exposure.

> **ℹ️ Delivery and duplicates**
>
Some supported paths enqueue delivery in the same transaction as the underlying write; other event paths are best effort. This does not guarantee delivery: enqueue, workers, network and receivers can fail, and retries are finite. Receivers must handle duplicate events idempotently. When the signed JSON body contains a stable `event_id`, verify the signature first and deduplicate on that body field, scoped to your integration. Do not use `operation_id`: several document events may share it. Older queued events may lack `event_id`; define a version-appropriate business idempotency rule without assuming identical operation IDs mean identical events.
## Verifying Deliveries

For POST deliveries with a configured secret, HMAC-SHA256 is computed over the exact JSON body (and, for V2, a timestamp). Verify it before processing the body. With no configured secret, the sender generates no valid signature; a signature-shaped header, URL or other header alone does not authenticate the sender. Protect and rotate the secret, use TLS, and scope the receiver’s authorization independently.

| Header | Value | Notes |
|--------|-------|-------|
| `X-MemoraNexus-Event` | Intended event type, e.g. `retain.completed` | Header is not signed; compare it with the verified body |
| `X-MemoraNexus-Event-Id` | The event's `event_id` | May be absent for older queued tasks; compare with the verified body rather than trusting the header |
| `X-MemoraNexus-Delivery-Id` | This event's delivery to this webhook | Delivery task identifier when present; not covered by the body signature |
| `X-MemoraNexus-Signature` | `sha256=<hex>` over the raw body | Automatically generated only when a secret is configured |
| `X-Hub-Signature-256` | Identical to `X-MemoraNexus-Signature` | Automatically generated only when signing is configured |
| `X-MemoraNexus-Signature-V2` | `t=<unix_seconds>,v1=<hex>` over `<t>.<raw body>` | Automatically generated only when signing is configured; freshness checks do not fully prevent replay |

`X-MemoraNexus-Signature` and `X-Hub-Signature-256` always carry the same value: same secret, same algorithm, same bytes. Verify whichever one your framework already understands; there is no reason to check both.

> **⚠️ Timestamp checks are not deduplication**
>
Body-only signatures do not establish freshness. V2 signs `<timestamp>.<raw body>` and is recomputed for each retry; reject timestamps outside your allowed window and use constant-time comparison. A valid request can still be replayed within that window, so persist an idempotency decision based on the verified body. Shared or leaked secrets invalidate the authentication assumption.
The following snippet demonstrates HMAC calculation only. Before production use, reject missing, malformed, repeated or oversized signature fields and invalid timestamps without raising an unhandled exception, and add persistent idempotency checks. Process an event only after verification and authorization.

```python

TOLERANCE_SECONDS = 300

def verify(secret: str, body: bytes, header: str) -> bool:
    """Verify an X-MemoraNexus-Signature-V2 header against the raw request body."""
    parts = dict(p.split("=", 1) for p in header.split(","))
    timestamp, received = parts["t"], parts["v1"]

    if abs(time.time() - int(timestamp)) > TOLERANCE_SECONDS:
        return False  # too old (or too far in the future) — treat as a replay

    expected = hmac.new(
        secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, received)
```

Two things to get right in any language:

- **Sign the raw bytes.** Re-serializing the parsed JSON changes whitespace and key order, and the signature will not match. Read the body before your framework decodes it.
- **Compare in constant time** (`hmac.compare_digest`, `crypto.timingSafeEqual`, …), never with `==`.

The HMAC covers the body (and V2 timestamp), not the event or ID headers. Compare event type and event ID with the verified JSON body; reject ambiguous duplicate headers. Do not trust a header solely because it has a MemoraNexus name. Legacy versions or intermediaries may produce duplicate headers, and older tasks may omit ID headers.

## Event Types

These payloads are illustrative, not proof of a live delivery. The serializer omits fields whose values are null; events and status behavior depend on the deployed version and configuration. Sample bank and document IDs are placeholders, not authority to access or modify data. The different example events reuse one `event_id` only as a placeholder; actual distinct events need distinct IDs, while retries of the same event keep its ID.

### `consolidation.completed`

Fired after MemoraNexus finishes consolidating new memories into observations for a bank.

**Payload:**

```json
{
  "event_id": "3f6c2a9e-8d41-4b7a-9c0e-5e2f1d7a6b48",
  "event": "consolidation.completed",
  "bank_id": "my-bank",
  "operation_id": "a1b2c3d4e5f6",
  "status": "completed",
  "timestamp": "2026-03-04T12:00:00Z",
  "data": {
    "observations_created": 3,
    "observations_updated": 1,
    "observations_deleted": null,
    "error_message": null
  }
}
```

**`data` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `observations_created` | `integer \| null` | Number of new observations created |
| `observations_updated` | `integer \| null` | Number of existing observations updated |
| `observations_deleted` | `integer \| null` | Number of observations deleted |
| `error_message` | `string \| null` | Set when `status` is `"failed"` |

**`status` values:** `"completed"` or `"failed"`

A consolidation that hits a temporary error while another consolidation is already pending for the same bank sends no event: it is not retried, the pending one does the same work and sends its own event.

---

### `retain.completed`

When configured, successful Retain paths can enqueue events for content items; grouping, failures and disabled delivery affect what is received. Check operation status separately and do not assume a batch yields exactly one received event per document.

**Payload:**

```json
{
  "event_id": "3f6c2a9e-8d41-4b7a-9c0e-5e2f1d7a6b48",
  "event": "retain.completed",
  "bank_id": "my-bank",
  "operation_id": "a1b2c3d4e5f6",
  "status": "completed",
  "timestamp": "2026-03-04T12:00:01Z",
  "data": {
    "document_id": "doc-abc123",
    "tags": ["meeting", "q1-2026"],
    "memory_unit_count": 12
  }
}
```

**`data` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `document_id` | `string \| null` | The document ID if one was provided in the retain request |
| `tags` | `string[] \| null` | Document-level tags applied during retain |
| `memory_unit_count` | `number \| null` | Memory units the document owns after this retain. `null` when the request carried no `document_id`. |

**Notes:**
- For async retain (`async: true`), `operation_id` matches the `operation_id` returned by the retain API.
- For sync retain, `operation_id` is a generated identifier for tracing purposes.
- A successful Retain may enqueue events for content items; retries may deliver duplicates and delivery can fail.
- `memory_unit_count: 0` is a diagnostic signal that the document currently owns no memory units. Source text is not saved when `store_document_text` is disabled; there may be other related memories. Before [reprocessing](../retain.md#when-a-mission-excludes-everything-in-a-document), verify original text and authorization, back up, and test in isolation: it queues replace-mode re-extraction that can remove existing units and may incur model costs.

---

### `memory_defense.triggered`

Fired when a bank's [Memory Defense](../memory-defense) policy acts on a retained item — once per item that is **redacted** or **blocked**. Items that pass cleanly do not fire an event. Requires a Memory Defense policy enabled on the bank and a webhook subscribed to this event type.

**Payload:**

```json
{
  "event_id": "3f6c2a9e-8d41-4b7a-9c0e-5e2f1d7a6b48",
  "event": "memory_defense.triggered",
  "bank_id": "my-bank",
  "operation_id": "a1b2c3d4e5f6",
  "status": "redact",
  "timestamp": "2026-03-04T12:00:02Z",
  "data": {
    "action": "redact",
    "detector": "sensitive_data",
    "document_id": "doc-abc123",
    "matched_types": ["github_token", "aws_access_key"],
    "message": "Sensitive data pattern matched: github_token, aws_access_key"
  }
}
```

**`data` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `action` | `string` | Action taken on the item: `"redact"` or `"block"` |
| `detector` | `string \| null` | The detector that matched (`"sensitive_data"`) |
| `document_id` | `string \| null` | The document ID if one was provided in the retain request |
| `matched_types` | `string[] \| null` | Labels of the redaction patterns that fired (e.g. `github_token`, `ssn_us`) |
| `message` | `string \| null` | Human-readable summary of what matched |

**`status` values:** mirrors `data.action` — `"redact"` or `"block"`.

**Notes:**
- `redact` reports a policy decision, not proof that every secret was removed or a memory was committed; inspect the operation and result. `block` reports a blocked item. For synchronous Retain a fully blocked processing group can return `422`; asynchronous Retain first returns a queued acknowledgement, so inspect operation status. Defense and event delivery depend on their configuration.

---

### `mental_model.refreshed`

Fired once per mental model refresh when it finishes, whatever started it: a manual refresh, a refresh schedule, or a refresh after consolidation.

**Payload:**

```json
{
  "event_id": "3f6c2a9e-8d41-4b7a-9c0e-5e2f1d7a6b48",
  "event": "mental_model.refreshed",
  "bank_id": "my-bank",
  "operation_id": "a1b2c3d4e5f6",
  "status": "completed",
  "timestamp": "2026-03-04T12:00:03Z",
  "data": {
    "mental_model_id": "team-preferences",
    "name": "Team preferences",
    "outcome": "content_written"
  }
}
```

**`data` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `mental_model_id` | `string` | The mental model that was refreshed |
| `name` | `string \| null` | The mental model's name; may be omitted when unavailable, including on failure. |
| `outcome` | `string \| null` | What the refresh did: `content_written`, `content_unchanged`, `content_preserved_no_new_facts`, or a `refresh_failed_*` value when it did not write |
| `failure_reason` | `string \| null` | Why the refresh did not write. Set when `status` is `"failed"` |
| `error_message` | `string \| null` | Set when `status` is `"failed"` |

**`status` values:** `"completed"` or `"failed"`

**Notes:**
- `operation_id` matches the `operation_id` returned by the refresh API.
- A refresh that is retried sends one event after its last attempt when event delivery succeeds. A verified refresh-refusal path preserves previous content; after a failure, check the current content and operation record rather than assuming its state.
- If the operation successfully recorded `outcome` and `failure_reason` in result metadata, they can be compared with the event; the metadata write may fail or be absent.
- Fields that are not set are left out of `data`.
