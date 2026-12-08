> **Deployment notice:** No MemoraNexus managed cloud, signup page, public package registry, or hosted inference endpoint is configured. Any cloud signup, pricing, hosted API key or catalog-publication instructions below describe an unverified historical workflow. Use a server and credentials you operate.

# MemoraNexus for Zapier

A [Zapier](https://zapier.com) app that brings [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) long-term memory into your Zaps — store content, search memories, get grounded answers, and start Zaps from memory events.

Built with the [Zapier Platform CLI](https://platform.zapier.com/). The source lives in the MemoraNexus monorepo. Publication, compatibility with this release, and real Zapier end-to-end operation have not been verified; see [Publishing](#publishing) for the historical workflow.

## What's included

### Actions

- **Retain Memory** (create) — store content in a memory bank (`POST /memories`). Processing is synchronous by default; enable `Process asynchronously` to queue work and track its operation ID. Current source, not yet released, accepts Boolean `true` and the exact string `"true"`; v1.0.0 accepts only Boolean `true`. Actual Zapier input types remain unverified.
- **Recall Memories** (search) — search a bank with a natural-language query (`POST /memories/recall`). The default `any` tag mode includes untagged memories; strict modes require nonempty tags. Tags do not replace authorization.
- **Reflect** (search) — get an LLM-synthesized answer (`POST /reflect`). The wrapper maps response `text` to `answer` and does not request `include.facts`; do not assume `based_on` is returned.

### Triggers (instant, via REST Hooks)

Each subscribes to MemoraNexus's webhook API (`POST /webhooks`) and is removed on teardown (`DELETE /webhooks/{id}`):

- **Retain Completed** — `retain.completed`, emitted after synchronous or asynchronous Retain for each document.
- **Consolidation Completed** — `consolidation.completed`; inspect `status`. Its payload includes status and may include counts or an error message; it does not contain full observation content or prove a mental model has refreshed.

> The API supports `memory_defense.triggered`, but the current Zapier source does not expose it as a trigger. Platform publication and compatibility remain unverified.

The **Bank** field on every action/trigger is a dynamic dropdown populated from `GET /v1/default/banks`. A new bank can be created on first retain when the server deployment permits it.

## Authentication

Provide the URL of a server you operate and, if it requires authentication, a bearer token:

- **API Key** — an operator-provided token, sent as `Authorization: Bearer <key>`. Leave it blank if your server runs without authentication.
- **API URL** — the address of your server. Hosted Zapier must be able to reach this address; `localhost` refers to the Zapier runtime, not your own computer. No managed MemoraNexus cloud is configured.

### Self-hosted

Point **API URL** at your instance. If it runs without auth, leave **API Key** blank — no `Authorization` header is sent. Configure authentication and network access controls before exposing a server. Triggers require the server to send outbound requests to the Zapier callback URL, subject to network and webhook destination policies. The connection has not been tested end-to-end against real Zapier.

> **Signature fix not yet released:** The current source validates `X-MemoraNexus-Signature: sha256=<hmac>` and rejects deliveries with a missing or empty subscription secret, missing raw body, or invalid HMAC signature; comparison uses constant time. It parses the verified raw body as a JSON object and rejects invalid or non-object JSON. The published v1.0.0 source instead skips verification when the secret is missing. The fix has been tested offline only; actual Zapier delivery of the subscription secret and raw body is unverified. The v1 HMAC alone does not provide freshness or replay protection; implement and verify durable idempotency using event IDs downstream. Validate the deployed app before trusting events.

## Development

```bash
npm install
npm run validate   # zapier validate — structural check, no login needed
npm test           # mocha + nock mock-based unit tests
```

The following commands interact with the server configured in the local gitignored `.env`; Retain writes data and model calls can incur costs. Use an isolated test server and verify its address and credentials before running them. Create or edit `.env` securely without overwriting existing credentials; set `authData_apiUrl` and, when required, `authData_apiKey`.

```bash
# `zapier invoke` reads authData_apiUrl and authData_apiKey from your existing .env.
# After verifying an isolated server, create a unique test bank ID for this run.
zapier_test_bank="zapier-test-$(node -e 'process.stdout.write(require("node:crypto").randomUUID())')"

npx zapier-platform invoke auth test
npx zapier-platform invoke trigger bankList
npx zapier-platform invoke create retain --inputData "{\"bank_id\":\"$zapier_test_bank\",\"content\":\"hello\"}"
npx zapier-platform invoke search recall --inputData "{\"bank_id\":\"$zapier_test_bank\",\"query\":\"hello\"}"
```

> The CLI binary is `zapier-platform` (v19 renamed it from `zapier`). `npx zapier-platform …`
> uses the local devDependency, so no global install or PATH setup is needed.

## Publishing

Requires a Zapier developer account (`npx zapier-platform login`); cannot run in CI without a `ZAPIER_DEPLOY_KEY`.

```bash
npx zapier-platform register "MemoraNexus"   # first time only — writes .zapierapprc (gitignored)
npx zapier-platform push                   # upload the current version (private/invite testing)
npx zapier-platform promote 1.0.0          # make a version the default for new users
```

Public-directory listing is a separate, manual step through Zapier's app review and requires a reachable test server and credentials where applicable.

> **Release note:** this integration is **not** released via the monorepo's `release-integration.sh` / `release-integration.yml` (those handle PyPI/npm). It is published to Zapier manually. `package.json` is marked `"private": true` so it can never be accidentally `npm publish`ed. Do not add `zapier` to `VALID_INTEGRATIONS` in `release-integration.sh`.
