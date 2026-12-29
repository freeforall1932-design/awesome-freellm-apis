# Source snapshots (external, MIT-licensed)

These are frozen copies of other projects' data, kept so the unified website
can be rebuilt reproducibly. They are **not** fork work — credit belongs to
the original projects. Both sources are MIT-licensed.

| File | Origin | Retrieved | Content |
| :--- | :--- | :--- | :--- |
| `free-llm-com-providers.json` | [github.com/nejib1/Free-LLM](https://github.com/nejib1/Free-LLM) → `data/providers.json` (catalog behind [free-llm.com](https://free-llm.com)) | 2026-12-29 | 101 providers, 578 models; file meta: generated 2026-12-29T03:50+01:00, updated 2026-12-28. MIT (`"license": "MIT"` in file). |
| `freellm-net-status-upstream.json` | [github.com/open-free-llm-api/awesome-freellm-apis](https://github.com/open-free-llm-api/awesome-freellm-apis) → root `status.json` | 2026-12-29 | Upstream's Dec 28 snapshot: 21 providers / 256 models (4 operational, 10 degraded, 7 unverified). Kept for comparison — the builder uses this fork's root `status.json` (Dec 13) as Source A; swap this file in after resyncing `main`. |
| `free-tier-changelog.md` | [github.com/nejib1/Free-LLM](https://github.com/nejib1/Free-LLM) → `FREE-TIER-CHANGELOG.md` | 2026-12-29 | free-llm.com's dated log of free-tier changes (limits cut, tiers ending). Reference snapshot; not consumed by the builder. |

## Refreshing

One-liner (fetches all three snapshots, then rebuilds): `bash fork-work/scripts/refresh-source-snapshots.sh`

Manual equivalent:

```bash
# free-llm.com catalog (nejib1/Free-LLM, main branch)
gh api repos/nejib1/Free-LLM/contents/data/providers.json --jq .content \
  | base64 -d > fork-work/research/_sources/free-llm-com-providers.json

# upstream freellm.net status snapshot
gh api repos/open-free-llm-api/awesome-freellm-apis/contents/status.json --jq .content \
  | base64 -d > fork-work/research/_sources/freellm-net-status-upstream.json

# rebuild website data + overlap report
python3 fork-work/scripts/build-unified-data.py
```
