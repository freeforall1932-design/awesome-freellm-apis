# free-llm-com/ — imported from free-llm.com

| Field | Value |
| --- | --- |
| Site | https://free-llm.com (live directory, guides, router) |
| GitHub source | https://github.com/nejib1/Free-LLM (MIT, owner `nejib1`) |
| Imported commit | `8491f5c7aa8dc07c2bd6d532c389f4d4d98f65c7` (2026-12-29 04:00:06 +0100) |
| Imported on | 2026-12-29 |
| License | MIT, © Free-LLM — see `LICENSE` |

## Is this the same site as upstream?

No. The upstream repo (`open-free-llm-api/awesome-freellm-apis`) takes its data from **freellm.net**.
free-llm.com is a separate project with its own owner (`nejib1`), its own catalog (101 providers, 578 models,
against 31 providers / 492 models on freellm.net) and its own router. The two sites are independent.

## What was imported

- `data/providers.json` — the full catalog as JSON (101 providers, 578 models), rebuilt nightly by the source repo.
- `apps/` — 10 small free-LLM apps (chat with PDF, research agent, Telegram bot, code review, commit message, YouTube summary, voice notes, web chat, news digest, text-to-JSON).
- `skills/free-llm-apis/SKILL.md` — Agent Skill for Claude and other agents.
- `FREE-TIER-CHANGELOG.md` — every free tier that started or ended, by date.
- `code-examples/` — per-provider example folders (131 folders: Python/JS/curl snippets + `frameworks/`), vendored 2026-12-29 from the same imported commit `8491f5c` as PR #3 (see fork-work README).
- `LICENSE` — the MIT license from the source repo.

## Not imported (available in the source repo)

- `router/` — the Free-LLM Router (Node.js program with its own tests and installer). Not copied because it is an application with its own release process.
- Localized READMEs and `CHANGELOG.md` for the router.
