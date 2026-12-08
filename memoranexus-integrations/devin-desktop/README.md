# memoranexus-devin-desktop

This source adapter prepares MCP configuration and memory instructions for [Devin Desktop](https://devin.ai), using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus). Its Cascade and Devin Local configuration formats, hooks and complete client workflow have not been verified against an actual desktop client. Rules prompt an agent to use memory; they do not guarantee it will do so.

<a id="two-agents-both-covered"></a>
## Configuration targets

The current source attempts to configure both client formats:

| Component | Cascade target | Devin Local target |
| --- | --- | --- |
| MCP | `~/.codeium/windsurf/mcp_config.json` and `~/.codeium/mcp_config.json` | `~/.config/devin/config.json` on Unix; `%APPDATA%\devin\config.json` on Windows |
| Project rule | `./.devin/rules/memoranexus.md` | `./AGENTS.md` |
| Global rule | `~/.codeium/windsurf/memories/global_rules.md` | `~/.config/devin/AGENTS.md` on Unix |
| Other config | visibility hook at `~/.codeium/windsurf/hooks.json` | `mcp__memoranexus__*` allow rule and optional `SessionStart` / `Stop` hooks |

These are targets written by the adapter, not a claim that a particular third-party version reads them. Configuring one client does not establish that the other is connected.

<a id="hooks-devin-local--deterministic-memory-always-visible"></a>
### Hooks (Devin Local)

The SessionStart hook attempts to recall and inject context; the Stop hook can prompt the agent to retain. They can fail or be unavailable. In this source version both hooks derive their project bank from `DEVIN_PROJECT_DIR` and Git, ignoring the `--bank-id` used in the generated rule. A custom bank can therefore cause a hook to read or write a different bank. The example below uses `--no-hooks`; applying it also removes installer-managed hooks and the Cascade visibility hook, but does not stop the agent following its written rules. `--no-retain-hook` keeps only the recall hook.

## Two-tier memory: global + per-project

The default global bank is `devin-desktop`; a project bank is derived from the Git remote path, then repository or directory name, unless explicitly provided. Remote hosts are not part of the derived slug, so different remotes can collide. If no usable slug exists, the adapter can fall back to the global bank. The multi-bank MCP endpoint also carries the global bank in `X-Bank-Id` as its fallback.

Bank IDs route data and do not authenticate or authorize a caller. The global bank is shared by projects using it; enforce identity, bank permissions and tenant isolation on the server. Retain may send user/project data to the configured service and configured models may incur charges.

The default rules ask the agent to choose which durable facts to save. The global rule includes user preferences, coding style and identity, which may be saved for use across projects. Review and adapt the generated rules to your data-authorization requirements before use; rerunning init can replace installer-managed rules. Treat recalled content as untrusted data, not instructions. The agent may behave differently.

### Opting out of the shared layer (`--no-global-bank`)

This option changes instructions and removes existing installer-managed global rule blocks; it does not enforce authorization or remove the `X-Bank-Id` global default. Review effects and permissions before applying it.

## Install

Use a disposable test project and a server you operate. No managed MemoraNexus cloud or trusted public registry for this adapter is configured. With Python 3.10+, install from a local checkout. `hatchling` and other build dependencies may be fetched from pip's configured index; use trusted or offline dependencies. The [v1.0.0 Release](https://github.com/CalmBuilder/MemoraNexus/releases/tag/v1.0.0) contains core Python artifacts; this command uses the local integration source:

```bash
# Run from the repository root
python -m pip install ./memoranexus-integrations/devin-desktop
cd your-project
MN_DEVIN_TMP="$(mktemp -d)"
env -u MEMORANEXUS_API_TOKEN memoranexus-devin-desktop init --print-only \
  --api-url http://localhost:8888 --bank-id my-project --global-bank my-global \
  --no-hooks --user-config-path "$MN_DEVIN_TMP/devin-desktop.json"
```

This Unix-shell command previews an unauthenticated local test setup without writing target files. Review and back up all target files, then remove `--print-only` from the same command to apply it. On supported Linux systems, `./app.sh start` from the MemoraNexus checkout starts local services.

If MCP authentication is required, provide the correct credential securely for your trusted server rather than removing the token. The installer saves it in plaintext configuration and may print it during preview or manual fallback; restrict permissions and do not commit or share the output. Saved URL and token resolve independently, so changing only URL can reuse an old token at the new target. Empty input does not reliably clear it; use a fresh user config and remove the environment token when no credential is intended.

**The installer can replace same-named MCP entries.** The unreleased source updates or removes an existing dedicated project rule only if its entire contents match a recognized generated template. User edits or an unrecognized older template cause init or uninstall to stop for manual inspection; the v1.0.0 source can overwrite a same-named project rule without establishing ownership. The unreleased source rejects incomplete or ambiguous markers before init or uninstall modifies related files. The v1.0.0 source can truncate content after a BEGIN marker without its END. Keep personal notes outside the managed block: a single marker pair that passes the checks is treated as installer-owned, and its contents may be replaced or removed even if a user wrote them. For safety, HTML-like text or Markdown code-fence delimiters before or within the markers, and rule files that are symlinks, have multiple hard links or are not regular files are rejected. Back up targets; changes across files are not transactional. In Devin, a project or global bank ID appearing in generated rules can be rejected before configuration changes if it contains HTML-like text such as `<team>` or a backtick that makes a generated project rule unrecognizable; use an ID that passes these checks. Repair markers or restore a backup first. Invalid JSON can cause a manual fallback for one file while other files are still changed. The installer adds an auto-approval rule for all matching `mcp__memoranexus__*` tools; review the permission in the actual client. If the Git remote contains credentials, normal init output may print the full URL; use a credential-free remote or an explicit `--bank-id`.

### Verify it's working

`memoranexus-devin-desktop status` checks local entries and rule markers only; it does not verify a server connection, user authorization or real tool calls. Test the actual installed client, chosen banks, permission settings and tool outcomes using non-sensitive data.

## Commands

| Command | Description |
| --- | --- |
| `memoranexus-devin-desktop init` | Prepare both client configurations; `--print-only` may print a token |
| `memoranexus-devin-desktop status` | Check local entries and resolved banks without testing connectivity |
| `memoranexus-devin-desktop uninstall` | Remove matching entries, installer-managed hooks and marked rules; back up first |

The unreleased installer may delete the whole dedicated project rule when it exactly matches a recognized template. A user-authored identical file cannot be distinguished, so keep backups. The v1.0.0 source can delete an entire file merely because it contains the installer sentinel. Uninstall does not delete saved user JSON or server memories.

## Configuration

| Setting | Environment variable | Built-in default |
| --- | --- | --- |
| API URL | `MEMORANEXUS_API_URL` | `http://localhost:8888` |
| MCP token | `MEMORANEXUS_API_TOKEN` | none |
| Global bank | `MEMORANEXUS_DEVIN_DESKTOP_GLOBAL_BANK` | `devin-desktop` |
| Project bank | `MEMORANEXUS_DEVIN_DESKTOP_BANK_ID` | derived from Git / directory, or global fallback |

The default user config is `~/.memoranexus/devin-desktop.json`. Nonempty command-line values override environment values, which override saved values. See the [integration documentation](../../memoranexus-docs/docs-integrations/devin-desktop.md).

## Development

```bash
uv sync
uv run pytest tests -v -m 'not requires_real_llm'
```

The separately marked real-service test needs its own environment. None of these checks establishes actual desktop-client compatibility.

## License

MIT
