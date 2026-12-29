# fork-work/ — work that lives only in this fork

Everything in this folder is **not part of the upstream project**
(`open-free-llm-api/awesome-freellm-apis`). The upstream files stay at the repository root so that the
fork can keep syncing with upstream. Each sub-folder says where its content came from.

| Folder | What it is | Belongs to / source |
| --- | --- | --- |
| `eb7cfdf-fork-snapshot/` | Full copy of the fork's original `main` commit `eb7cfdf` ("chore: sync README from freellm.net data", 2026-12-13). It was an unrelated root commit with no shared history with upstream, which is why "Sync fork" was blocked. The files are kept here for reference; the root now follows upstream. | Fork `freeforall1932-design/awesome-freellm-apis` (created from upstream 2026-10-14). Content originally generated from freellm.net data. |

## Why the sync was blocked

- The fork's `main` had a single root commit (`eb7cfdf`).
- Upstream `main` has 319 commits with root `547c9f7`.
- Git found no common ancestor, so a fast-forward or normal merge was impossible.
- The fix was to merge `upstream/main` into the working branch with `--allow-unrelated-histories` and take upstream's version of each shared file. The old fork version was preserved in `eb7cfdf-fork-snapshot/`.
