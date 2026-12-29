# Is free-llm.com the same website as this repo's upstream? — No.

**Question (2026-12-29):** the guide at
<https://free-llm.com/guides/ultimate-free-llm-api-guide> — is it the same
website as the one behind this repo (freellm.net)? If different, what is its
GitHub source?

## Verdict

**Different websites, different owners, different GitHub repos — same mission.**

| | This repo's upstream site | free-llm.com |
| :--- | :--- | :--- |
| Website | [freellm.net](https://freellm.net) | [free-llm.com](https://free-llm.com) |
| GitHub source | [open-free-llm-api/awesome-freellm-apis](https://github.com/open-free-llm-api/awesome-freellm-apis) — **this fork's parent**; the daily bot syncs freellm.net data into the READMEs/`STATUS.md`/`status.json` | [nejib1/Free-LLM](https://github.com/nejib1/Free-LLM) — its README states every table is “rebuilt every night from the free-llm.com database”; `data/providers.json` is the machine-readable catalog |
| Maintainer signals | Commits by `github-actions[bot]` + maintainer `mujian2026`; companion app [Lapwing](https://github.com/open-free-llm-api/lapwing) | Author `nejib1`; ships the Free-LLM Router npm package (`free-llm` v1.6.3) |
| Size (Dec 2026) | 23 providers / 296 models in this fork's Dec 13 snapshot (upstream status.json Dec 28: 21 / 256) | 101 providers / 578 models (catalog generated 2026-12-29) |
| License | MIT | MIT |

The two sites overlap on the obvious providers (Groq, OpenRouter, NVIDIA NIM,
Google AI Studio, Cloudflare, Cohere…) and even use look-alike features — each
has a playground, a config/integrations section, a status page, and a
local failover gateway (Lapwing vs Free-LLM Router). But they are **not** the
same project: different domains, different GitHub orgs/users, different
catalogs, different extra features (see the offerings inventory next door).

## Overlap, quantified (merged dataset)

From `scripts/build-unified-data.py` → `provider-overlap.md`:

- **110 unified providers**
- **14 in both** directories (5 under different slugs: `groq`→`groq-cloud`,
  `google-gemini`→`google-ai-studio`, `kilo-code`→`kilo-gateway`,
  `ovhcloud-ai-endpoints`→`ovh-ai`, `z-ai-zhipu-ai`→`z-ai`)
- **9 only in this repo** (freellm.net sync): OpenCode Zen, LLM7.io, Mistral AI,
  Perch AI, Chutes.ai, Glhf.chat, Grok (xAI), Ollama Cloud, Cline
- **87 only on free-llm.com**, including 9 local/self-hosted tools and dozens
  of regional/trial gateways (full table in `provider-overlap.md`)

So free-llm.com is the larger directory, but this repo's sync tracks 9
providers it doesn't — a merge beats either alone. That's what
`../website/` renders, with per-provider source badges so nothing is hidden.

## Why this matters for the sync block

The fork's “Sync fork” problem (unrelated histories with the *freellm.net*
parent — see `../README.md` §1) is a separate issue from free-llm.com: nothing
in free-llm.com can be synced *into* the bot-owned READMEs, because the bot
regenerates them from freellm.net data daily. Merging the two catalogs
therefore has to live in additive fork space (`fork-work/`) — or go upstream
as a PR to `open-free-llm-api/awesome-freellm-apis` if the freellm.net
maintainers want those providers tracked.
