#!/usr/bin/env python3
"""Merge the two free-LLM catalogs into one JSON file for the unified website.

Sources
  * free-llm.com catalog   ../free-llm-com/data/providers.json   (MIT, nejib1/Free-LLM)
  * freellm.net live status ../../status.json                     (upstream open-free-llm-api/awesome-freellm-apis)
  * guides + apps lists    ../free-llm-com/apps/README.md and the guide index below

Output: data/catalog.json

Run:  python3 build_data.py
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLLM = HERE.parent / "free-llm-com" / "data" / "providers.json"
STATUS = HERE.parent.parent / "status.json"
APPS_README = HERE.parent / "free-llm-com" / "apps" / "README.md"
OUT = HERE / "data" / "catalog.json"

# Same provider, different slug on the two sites.
ALIASES = {
    "google-gemini": "google-ai-studio",
    "groq": "groq-cloud",
    "amd": "amd-radeon-cloud-china",
    "kilo-code": "kilo-gateway",
    "ovhcloud-ai-endpoints": "ovh-ai",
    "z-ai-zhipu-ai": "z-ai",
}

# Guide index copied from the free-llm.com README "Guides" table (titles + URLs only).
GUIDES = [
    ("Getting started", "Best free LLM APIs in 2027", "https://free-llm.com/guides/best-free-llm-apis-2027"),
    ("Getting started", "Ultimate free LLM API guide", "https://free-llm.com/guides/ultimate-free-llm-api-guide"),
    ("Getting started", "Free Gemini API key: limits and setup", "https://free-llm.com/guides/free-gemini-api-key-setup"),
    ("Getting started", "Gemini vs ChatGPT: the free tiers", "https://free-llm.com/guides/gemini-vs-chatgpt-free"),
    ("Getting started", "Best free LLM APIs in 2026", "https://free-llm.com/guides/best-free-llm-apis-2026"),
    ("Coding", "Claude Code for free", "https://free-llm.com/guides/claude-code-free"),
    ("Coding", "Best free LLMs for coding", "https://free-llm.com/guides/best-free-llm-for-coding"),
    ("Coding", "DeepSeek for free through an API", "https://free-llm.com/guides/free-deepseek-api"),
    ("Coding", "How to use OpenRouter", "https://free-llm.com/guides/how-to-use-openrouter"),
    ("Coding", "Free embeddings APIs", "https://free-llm.com/guides/free-embeddings-api"),
    ("Going further", "Never hit a rate limit: fallback chains", "https://free-llm.com/guides/free-llm-fallback-system"),
    ("Going further", "Free LLM API rate limits compared", "https://free-llm.com/guides/free-llm-api-rate-limits"),
    ("Going further", "Free vision LLM APIs", "https://free-llm.com/guides/free-vision-llm-apis"),
    ("Going further", "OpenRouter alternatives", "https://free-llm.com/guides/openrouter-alternatives"),
    ("Going further", "Local LLMs with Ollama", "https://free-llm.com/guides/local-llm-ollama-guide"),
    ("Monthly report", "What changed in December 2026", "https://free-llm.com/guides/free-llm-apis-december-2026-what-changed"),
    ("Monthly report", "What changed in November 2026", "https://free-llm.com/guides/free-llm-apis-november-2026-what-changed"),
    ("Monthly report", "2026 in review", "https://free-llm.com/guides/free-llm-apis-2026-year-in-review"),
]


def upstream_url(slug: str) -> str:
    return f"https://freellm.net/providers/{slug}"


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def parse_apps() -> list[dict]:
    apps = []
    for line in APPS_README.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|$", line)
        if not m or not m.group(1).startswith("[") or line.startswith("| App"):
            continue
        name_m = re.match(r"\[(.+?)\]\((.+?)\)", m.group(1))
        if not name_m:
            continue
        apps.append({
            "name": name_m.group(1),
            "folder": "free-llm-com/apps/" + name_m.group(2).strip("/"),
            "what": m.group(2),
            "type": m.group(3),
        })
    return apps


def main() -> None:
    fllm = load_json(FLLM)
    status = load_json(STATUS)

    status_by_slug = {}
    for p in status["providers"]:
        slug = ALIASES.get(p["slug"], p["slug"])
        status_by_slug[slug] = p

    providers: dict[str, dict] = {}

    for p in fllm["providers"]:
        slug = p["slug"]
        st = status_by_slug.get(slug)
        models = p.get("models") or []
        providers[slug] = {
            "id": slug,
            "name": p["name"],
            "type": p.get("type"),
            "free_tier": p.get("free_tier"),          # truly_free | trial_credits
            "category": p.get("category"),            # renewable | permanent | trial_credit
            "signup": p.get("signup_requirement"),    # registration | no | phone_verification | credit_card
            "rate_limit": p.get("rate_limit"),
            "daily_limit": p.get("daily_limit"),
            "credits": p.get("credits"),
            "credits_duration": p.get("credits_duration"),
            "openai_compatible": bool(p.get("openai_compatible")),
            "base_url": p.get("openai_base_url") or p.get("base_url"),
            "website": p.get("website"),
            "key_help_url": p.get("key_help_url"),
            "model_count": len(models),
            "models": [m["name"] for m in models[:8]],
            "sources": ["free-llm.com"],
            "links": {"free_llm": p["url"], "freellm_net": None},
            "status": None,
        }
        if st:
            providers[slug]["sources"].append("freellm.net")
            providers[slug]["links"]["freellm_net"] = upstream_url(st["slug"])
            providers[slug]["status"] = {
                "label": st["status"],
                "free_models": st.get("free_models_count"),
                "probe_ok": st.get("probe_ok"),
                "probe_failing": st.get("probe_failing"),
                "max_context": st.get("max_context"),
                "protocols": st.get("verified_protocols", []),
                "tagline": st.get("tagline"),
            }
            if not providers[slug]["base_url"]:
                providers[slug]["base_url"] = st.get("base_url")
            if not providers[slug]["key_help_url"]:
                providers[slug]["key_help_url"] = st.get("api_key_url")

    # Providers that only the freellm.net status page tracks.
    for p in status["providers"]:
        slug = ALIASES.get(p["slug"], p["slug"])
        if slug in providers:
            continue
        providers[slug] = {
            "id": slug,
            "name": p["provider"],
            "type": None,
            "free_tier": None,
            "category": None,
            "signup": None,
            "rate_limit": None,
            "daily_limit": None,
            "credits": None,
            "credits_duration": None,
            "openai_compatible": any("OpenAI" in x for x in p.get("verified_protocols", [])),
            "base_url": p.get("base_url"),
            "website": None,
            "key_help_url": p.get("api_key_url"),
            "model_count": 0,
            "models": [],
            "sources": ["freellm.net"],
            "links": {"free_llm": None, "freellm_net": upstream_url(p["slug"])},
            "status": {
                "label": p["status"],
                "free_models": p.get("free_models_count"),
                "probe_ok": p.get("probe_ok"),
                "probe_failing": p.get("probe_failing"),
                "max_context": p.get("max_context"),
                "protocols": p.get("verified_protocols", []),
                "tagline": p.get("tagline"),
            },
        }

    rows = sorted(providers.values(), key=lambda r: r["name"].lower())
    both = [r for r in rows if len(r["sources"]) == 2]
    summary = {
        "unique_providers": len(rows),
        "free_llm_providers": len(fllm["providers"]),
        "free_llm_models": fllm.get("model_count"),
        "freellm_providers": len(status["providers"]),
        "freellm_free_models": status["summary"]["total_free_models"],
        "in_both": len(both),
        "renewable_or_permanent": sum(1 for r in rows if r["free_tier"] == "truly_free"),
        "trial_credits": sum(1 for r in rows if r["free_tier"] == "trial_credits"),
        "no_card": sum(1 for r in rows if r["signup"] in ("registration", "no")),
        "operational": sum(1 for r in rows if r["status"] and r["status"]["label"] == "Operational"),
    }

    catalog = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sources": {
            "free_llm": {
                "name": "Free-LLM (free-llm.com)",
                "url": "https://free-llm.com",
                "github": "https://github.com/nejib1/Free-LLM",
                "license": "MIT",
                "updated_at": fllm.get("updated_at"),
                "generated_at": fllm.get("generated_at"),
            },
            "freellm_net": {
                "name": "FreeLLM.net (upstream awesome list)",
                "url": "https://freellm.net",
                "github": "https://github.com/open-free-llm-api/awesome-freellm-apis",
                "license": "MIT",
                "updated_at": status.get("catalog_updated_at"),
                "generated_at": status.get("generated_at"),
            },
        },
        "summary": summary,
        "providers": rows,
        "guides": [{"group": g, "title": t, "url": u} for g, t, u in GUIDES],
        "apps": parse_apps(),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT} — {summary}")


if __name__ == "__main__":
    main()
