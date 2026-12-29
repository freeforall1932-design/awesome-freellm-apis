# fork-work/ — everything in this fork that is not upstream

Everything in this folder is **not part of the upstream project** (`open-free-llm-api/awesome-freellm-apis`).
The upstream files stay at the repository root so the fork can keep syncing with upstream.
Each sub-folder says where its content came from.

| Folder | What it is | Belongs to / source |
| --- | --- | --- |
| `eb7cfdf-fork-snapshot/` | Full copy of the fork's original `main` commit `eb7cfdf` ("chore: sync README from freellm.net data", 2026-12-13). It was an unrelated root commit, which is why "Sync fork" was blocked. Kept for reference. | Fork `freeforall1932-design/awesome-freellm-apis` (created from upstream 2026-10-14). Content originally generated from freellm.net data. |
| `free-llm-com/` | Data, apps and agent skill imported from **free-llm.com**. See `free-llm-com/PROVENANCE.md`. | GitHub `nejib1/Free-LLM`, MIT, © Free-LLM |
| `website/` | **Unified website** that merges the free-llm.com catalog with the freellm.net status data from the upstream repo. See `website/README.md`. | Built in this fork from the two sources above |

## Why the upstream sync was blocked

- The fork's `main` had a single root commit (`eb7cfdf`).
- Upstream `main` has 319 commits with root `547c9f7`.
- Git found no common ancestor, so a fast-forward or a normal merge was impossible.
- Fix: merge `upstream/main` into this branch with `--allow-unrelated-histories` and take upstream's version of each shared file. The old fork version is kept in `eb7cfdf-fork-snapshot/`.

## Run the website

```bash
cd fork-work && python3 build_data.py   # optional: rebuild website/data/catalog.json
cd fork-work && python3 -m http.server 8080
# open http://localhost:8080/website/
```
