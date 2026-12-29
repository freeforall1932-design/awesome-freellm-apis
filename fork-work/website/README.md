# Unified free-LLM website

A static site that shows both free-LLM directories in one place:

- **free-llm.com** (`../free-llm-com/data/providers.json`, MIT, GitHub `nejib1/Free-LLM`): 101 providers, 578 models, rate limits, sign-up type, base URLs.
- **freellm.net** (`../../status.json`, the upstream `open-free-llm-api/awesome-freellm-apis` repo): daily live status for 21 providers.

Providers that appear on both sites are merged into one card (15 providers). Six more upstream providers use different slugs on free-llm.com and are matched by an alias table in `build_data.py`. Result: **107 unique providers**.

## Are they the same website?

No. free-llm.com and freellm.net are two independent projects with different owners, data and domains. The upstream repo takes its data from freellm.net. The GitHub source of free-llm.com is `nejib1/Free-LLM`.

## Files

| File | Purpose |
| --- | --- |
| `index.html`, `styles.css`, `app.js` | The site: no build step, no dependencies. |
| `build_data.py` | Merges both sources into `data/catalog.json`. Re-run it after either source updates. |
| `data/catalog.json` | Generated. Merged providers, guides index and app list. |

## Run it

From `fork-work/`:

```bash
python3 build_data.py
python3 -m http.server 8080 --bind 0.0.0.0
```

Then open `http://localhost:8080/website/`. Serve from `fork-work/` (not from `website/`), because the page links to the imported JSON feed and apps.

## Attribution

Data and guides come from free-llm.com (MIT, © Free-LLM) and freellm.net / awesome-freellm-apis (MIT). This site is an independent index and is not affiliated with any provider.
