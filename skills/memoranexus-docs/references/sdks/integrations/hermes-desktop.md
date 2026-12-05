
> **Availability:** The MemoraNexus website, managed cloud, public package and image registries, and historical benchmark services are not configured. Replace example values with services you operate.

# Hermes Desktop

Configure [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) as the memory provider for the **[Hermes](https://github.com/NousResearch/hermes-agent) desktop app** — entirely from Settings. No `config.json`, no `.env`, no terminal. Pick a mode, paste an API key, and Hermes remembers across every session.

> **💡 Tip**
>
Prefer the command line, or running Hermes as a CLI/gateway? See the [Hermes Agent integration](hermes.md) for the `hermes memory setup` wizard, plugin architecture, and the full configuration reference.
> **📝 MemoraNexus now installs from the Hermes plugin catalog**
>
Nous Research moved every memory provider out of the Hermes core tree. The desktop app handles this for you: it installs the catalog plugin the first time an agent starts, and your settings, bank and API key are unchanged. Nothing in this guide changes. See What Changes Now That MemoraNexus Is a Hermes Plugin if you also use the CLI.
## Setup

**1. Open Settings → Memory & Context.** In the **Memory Provider** dropdown, choose **MemoraNexus**.



**2. Fill in the MemoraNexus settings panel.** Selecting MemoraNexus reveals its configuration fields:



| Field             | What it does                                                                                    | Default                              |
| ----------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------ |
| **Mode**          | Use `Local External` for a running server; `Cloud` requires a separately configured hosted service | `Cloud`                              |
| **API key**       | Authenticates with the MemoraNexus API — stored as a write-only secret                            | —                                    |
| **API URL**       | The MemoraNexus endpoint                                                                          | `http://localhost:8888` |
| **Bank ID**       | Which memory bank this Hermes profile reads and writes                                          | `hermes`                             |
| **Recall budget** | How hard recall works each turn: `low` / `mid` / `high`                                         | `mid`                                |

**3. Click Save.** That's it — Hermes now has persistent long-term memory.

## Connection Modes

### Hosted service

A MemoraNexus hosted service is not configured. Do not use a cloud signup or key-creation instruction until your operator has provided a compatible endpoint and authentication.

### Local External

Already running your own MemoraNexus instance (Docker or self-hosted)? Choose **Local External** and set the **API URL** to your instance (for example `http://localhost:8888`). Your memory never leaves your infrastructure.

## How Memory Is Stored

Your settings are saved to the right place automatically:

- **API key** goes to the secret store — it's never read back into the form (you'll see an _API key set_ badge once it's saved).
- **Mode, API URL, Bank ID, and Recall budget** are written to your Hermes profile config.

Each profile points at one **Bank ID**, so memory is isolated per profile and follows you across every machine that profile runs on.

## Next Steps

- **Hermes CLI / plugin setup:** [Hermes Agent integration](hermes.md)
- **Hermes Agent:** [github.com/NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)
