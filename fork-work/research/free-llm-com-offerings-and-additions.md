# What free-llm.com offers (crawl inventory) — and what can be added to this repo

Crawled 2026-12-29: free-llm.com homepage, `/guides/ultimate-free-llm-api-guide`,
`/status`, `sitemap.xml`, and the GitHub source
[nejib1/Free-LLM](https://github.com/nejib1/Free-LLM) (MIT).

## 1. Site inventory (from sitemap + pages visited)

**Directory core**
- `/` — provider directory (101 providers as cards/table; signup, top model,
  free limits, daily live-check result per provider)
- `/provider/<slug>` ×101 — one page per provider (guide links also use `/api/<slug>`)
- `/free-models/<model>` ×50+ — per-model pages (e.g. `gpt-oss-120b`, `glm-5.3-flash`)
- `/models` — searchable model browser (name, context, vision)
- `/new-free-models` — newly added free models feed
- `/compare` — side-by-side provider comparison

**Trust / freshness**
- `/status` — every provider checked daily, **30 days of history**, uptime %,
  answer times, real-request tests where possible (88/88 online at crawl time)
- `/changelog` + RSS + repo `FREE-TIER-CHANGELOG.md` (62 KB) — dated log of
  free-tier changes (limits cut, tiers ending, models retiring)
- Taxonomy that separates **permanent / renewable / trial-credit** offers, so
  “free” that renews isn't mixed with one-off signup credits

**Content**
- `/guides/*` (~18) — e.g. *Ultimate Free LLM API Guide*, *Best Free LLM APIs
  2026 / 2027*, *Rate Limits*, *Fallback System*, *Best Free LLM for Coding*,
  *Free Vision LLM APIs*, *Free Embeddings API*, plus monthly “what changed” posts
- `/integrations/*` (21) — Claude Code, Codex CLI, OpenCode, Aider, Qwen Code,
  Goose, Crush, Gemini CLI, Cline, Roo Code, Kilo Code, Continue, Zed,
  Cursor, JetBrains AI Assistant, Open WebUI, LibreChat, LobeChat,
  OpenAI SDK, Anthropic SDK, MCP
- `/use-cases`, `/best-practices`, `/faq`, `/glossary`, `/find-free-llm-api`, `/setup`

**Tools & community**
- `/playground`, `/free-llm-api-keys`
- **Free-LLM Router** (`/router`, npm `free-llm`): one local OpenAI/Anthropic/
  Responses/Ollama/MCP endpoint over all your free keys, auto-failover,
  self-updating catalog, installers for Windows/macOS/Linux
- `/submit` + voting + `/hall-of-fame` — community submissions & leaderboard;
  `/advertise`, `/about`, `/privacy`, `/terms`

**GitHub-side extras (nejib1/Free-LLM repo)**
- `data/providers.json` (293 KB) — full catalog as JSON (our merge source)
- `router/` — the Router app source + `catalog.snapshot.json`
- `skills/free-llm-apis/` — an **Agent Skill** packaging the directory for agents
- `apps/` ×10 starter apps (web-chat, telegram-bot, youtube-summary,
  chat-with-pdf, code-review, commit-message, json-extract, news-digest,
  research-agent, voice-notes)
- `code-examples/<provider>/` ×~90 folders (one per provider) + `frameworks/`
- 5-language READMEs (~100 KB each), `STATUS.md`, `CHANGELOG.md`, `CONTRIBUTORS.md`

**Catalog composition:** API 45 · Proxy 20 · Trial Credits 27 · Local 9 —
signup: no-card 38 · free-account 41 · phone 13 · credit-card 9.

## 2. What this repo / freellm.net has that free-llm.com doesn't

- Daily bot-regenerated GitHub READMEs in 7 languages with diffable history
- `status.json` machine snapshot incl. verified protocols + key URLs
- freellm.net playground & one-click config generator; **Lapwing** desktop
  gateway (the Router's analogue)
- 9 providers free-llm.com lacks (OpenCode Zen, LLM7.io, Mistral AI, Perch AI,
  Chutes.ai, Glhf.chat, Grok (xAI), Ollama Cloud, Cline) — see `provider-overlap.md`

## 3. Additions backlog for this repo (prioritized)

Where = **fork-work** (safe from the sync bot) vs **upstream PR** (required for
bot-owned files — never edit those in the fork; see `../README.md`).

| # | Addition | Source on free-llm.com | Where | Priority |
| :- | :--- | :--- | :--- | :--- |
| 1 | 87 extra providers in a browsable directory | `/provider/*`, `data/providers.json` | ✅ Done — `fork-work/website/` (merged, badged by source) | P0 |
| 2 | Renewing vs trial-credit labeling | `category` / `free_tier` fields | ✅ Done — badges in website; upstream PR if wanted in READMEs | P0 |
| 3 | Local/self-hosted tools section | 9 `Local` providers | ✅ Done — type filter in website | P0 |
| 4 | JSON feed of the whole directory | `data/providers.json` | ✅ Done — `website/data/providers.json` | P0 |
| 5 | 30-day status history | `/status` | fork-work: append daily `status.json` snapshots under `fork-work/status-history/` + render sparkline; link out meanwhile | P1 |
| 6 | Free-tier changelog | `FREE-TIER-CHANGELOG.md`, `/changelog`+RSS | fork-work: start `fork-work/research/free-tier-changelog.md` seeded from upstream file (MIT, attributed); long-term upstream PR | P1 |
| 7 | Full compare view | `/compare` | fork-work website: filters already approximate it — add a compare tray (pin 2–3 providers) | P1 |
| 8 | Model browser page | `/models`, `/free-models/*` | fork-work website: cards show top models/context now; full search page later | P2 |
| 9 | Integrations index | `/integrations/*` (21) | fork-work: `research/integrations-index.md` linking the 21 guides + our 3 local ones | P2 |
| 10 | Per-provider code examples | `code-examples/<slug>/` ×~90 | link out to nejib1 repo (MIT) rather than vendoring; or vendor a curated subset with attribution | P2 |
| 11 | Guide summaries (rate limits, fallback, coding picks…) | `/guides/*` | fork-work: short original summaries + links (don't copy text wholesale) | P3 |
| 12 | Starter apps | `apps/` ×10 | link out; vendor only if licensing/attribution kept | P3 |
| 13 | Agent Skill packaging | `skills/free-llm-apis/` | fork-work: point agents at `website/data/providers.json` | P3 |
| 14 | Community voting / hall of fame | `/hall-of-fame`, `/submit` | upstream-dependent (needs freellm.net backend); our issue template already accepts submissions | P3 |

**Rule honoured throughout:** items 1–4 already live in `fork-work/` (additive
only); anything touching the bot-owned root READMEs/`STATUS.md`/`status.json`
must go to `open-free-llm-api/awesome-freellm-apis` as a PR — the daily sync
would overwrite fork-side edits anyway.
