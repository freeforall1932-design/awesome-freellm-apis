#!/usr/bin/env python3
"""
Build the unified provider dataset for fork-work/website/.

Source A (this repo):  ../..//status.json at repo root -- the snapshot synced
                       daily from freellm.net by the upstream bot.
Source B (free-llm.com): research/_sources/free-llm-com-providers.json --
                       MIT-licensed catalog snapshot from
                       https://github.com/nejib1/Free-LLM (data/providers.json).

Matching is by slug, with ALIASES below for the providers whose slugs differ
between the two directories. Providers found in only one source are kept and
flagged (in_repo / in_free_llm_com) so the website can filter by source.

Outputs:
  website/data/providers.json   (machine-readable unified dataset)
  website/data.js               (same data as JS globals, for file:// use)
  research/provider-overlap.md  (generated overlap report -- do not hand-edit)

Re-run after refreshing either source snapshot:
  python3 fork-work/scripts/build-unified-data.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # repo root
FORK = ROOT / "fork-work"
A_PATH = ROOT / "status.json"                        # this repo (freellm.net sync)
B_PATH = FORK / "research" / "_sources" / "free-llm-com-providers.json"
OUT_JSON = FORK / "website" / "data" / "providers.json"
OUT_JS = FORK / "website" / "data.js"
OUT_OVERLAP = FORK / "research" / "provider-overlap.md"
HISTORY_DIR = FORK / "status-history"  # daily status.json snapshots (see status-history/README.md)

# this-repo slug -> free-llm.com slug (same provider, different slug)
ALIASES = {
    "kilo-code": "kilo-gateway",                 # Kilo Code vs Kilo AI Gateway
    "google-gemini": "google-ai-studio",         # Google Gemini vs Google AI Studio
    "groq": "groq-cloud",                        # Groq vs GroqCloud
    "ovhcloud-ai-endpoints": "ovh-ai",           # OVHcloud AI Endpoints vs OVH AI Endpoints
    "z-ai-zhipu-ai": "z-ai",                     # Z AI (Zhipu AI) vs Z.AI (GLM)
    "amd": "amd-radeon-cloud-china",             # upstream's newest provider (Dec 28 status.json)
}

SIGNUP_LABELS = {
    "no": "No card",
    "registration": "Free account",
    "phone_verification": "Phone verification",
    "credit_card": "Card required",
}


def fmt_ctx(tokens):
    if not tokens:
        return None
    if tokens >= 999_000:
        return "1M"
    if tokens >= 1000:
        return f"{round(tokens / 1000)}K"
    return str(tokens)


def main():
    a_doc = json.loads(A_PATH.read_text(encoding="utf-8"))
    b_doc = json.loads(B_PATH.read_text(encoding="utf-8"))
    a_providers = a_doc.get("providers", [])
    b_providers = b_doc.get("providers", [])
    b_by_slug = {p["slug"]: p for p in b_providers}

    matched, a_only = [], []
    used_b = set()
    unified = []

    for a in a_providers:
        b_slug = ALIASES.get(a["slug"], a["slug"])
        b = b_by_slug.get(b_slug)
        if b is not None:
            used_b.add(b["slug"])
            matched.append((a, b))
        else:
            a_only.append(a)
        unified.append(merge(a, b))

    b_only = [p for p in b_providers if p["slug"] not in used_b]
    for b in b_only:
        unified.append(merge(None, b))

    # stable, friendly order: matched first (by name), then repo-only, then free-llm-only
    def sort_key(rec):
        group = 0 if (rec["in_repo"] and rec["in_free_llm_com"]) else (1 if rec["in_repo"] else 2)
        return (group, rec["name"].lower())

    unified.sort(key=sort_key)

    meta = {
        "generated_at": (b_doc.get("generated_at") or "")[:10],
        "repo_snapshot_date": a_doc.get("generated_at"),
        "free_llm_com_snapshot_date": b_doc.get("updated_at", "")[:10],
        "sources": [
            {
                "id": "repo",
                "label": "This repo (synced from freellm.net)",
                "site": "https://freellm.net",
                "github": "https://github.com/open-free-llm-api/awesome-freellm-apis",
                "fork": "https://github.com/freeforall1932-design/awesome-freellm-apis",
                "providers": len(a_providers),
                "models": a_doc.get("summary", {}).get("total_free_models"),
                "snapshot": a_doc.get("generated_at"),
            },
            {
                "id": "free-llm.com",
                "label": "free-llm.com",
                "site": "https://free-llm.com",
                "github": "https://github.com/nejib1/Free-LLM",
                "providers": b_doc.get("provider_count", len(b_providers)),
                "models": b_doc.get("model_count"),
                "snapshot": b_doc.get("updated_at", "")[:10],
            },
        ],
        "stats": {
            "unified_providers": len(unified),
            "matched": len(matched),
            "repo_only": len(a_only),
            "free_llm_com_only": len(b_only),
            "local_tools": sum(1 for p in unified if p.get("type") == "Local"),
        },
    }

    status_history = load_status_history()
    meta["status_history"] = {
        "snapshots": sorted({pt["date"] for pts in status_history.values() for pt in pts}),
        "points": sum(len(pts) for pts in status_history.values()),
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = {"meta": meta, "providers": unified, "status_history": status_history}
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_JS.write_text(
        "window.UNIFIED_META = " + json.dumps(meta, ensure_ascii=False) + ";\n"
        "window.UNIFIED_PROVIDERS = " + json.dumps(unified, ensure_ascii=False) + ";\n"
        "window.UNIFIED_STATUS_HISTORY = " + json.dumps(status_history, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    write_overlap(OUT_OVERLAP, meta, matched, a_only, b_only)
    print(f"matched={len(matched)} repo_only={len(a_only)} free_llm_only={len(b_only)} unified={len(unified)}")
    print("repo-only:", ", ".join(p["provider"] for p in a_only))
    print(f"wrote {OUT_JSON}\n      {OUT_JS}\n      {OUT_OVERLAP}")


def merge(a, b):
    """Merge one provider from source A (may be None) and/or source B."""
    a_models = a.get("free_models_count") if a else None
    b_models_list = (b or {}).get("models") or []
    b_models = len(b_models_list) if b else None

    # top models: free-llm.com model names, chat first
    top_models = []
    if b_models_list:
        chat = [m for m in b_models_list if m.get("kind") == "chat"]
        ordered = chat + [m for m in b_models_list if m.get("kind") != "chat"]
        top_models = [m.get("name") for m in ordered[:4] if m.get("name")]

    # context: prefer the largest contextual window we know about
    ctx_tokens, ctx_label = None, None
    if b_models_list:
        sized = [m for m in b_models_list if m.get("context_tokens")]
        if sized:
            big = max(sized, key=lambda m: m["context_tokens"])
            ctx_tokens, ctx_label = big["context_tokens"], big.get("context") or fmt_ctx(big["context_tokens"])
    if a and a.get("max_context"):
        if not ctx_tokens or a["max_context"] > ctx_tokens:
            ctx_tokens = a["max_context"]
            ctx_label = fmt_ctx(ctx_tokens)

    # limits text (free-llm.com gives structured limits; repo gives a tagline)
    limits_parts = []
    if b:
        if b.get("rate_limit"):
            limits_parts.append(b["rate_limit"])
        if b.get("daily_limit") and b["daily_limit"].lower() not in ("unlimited", "none", ""):
            limits_parts.append(b["daily_limit"])
        if b.get("credits"):
            limits_parts.append(f"Credits: {b['credits']}")
    limits_text = " · ".join(limits_parts) if limits_parts else None

    # provider type
    ptype = b.get("type") if b else None
    if not ptype:
        protocols = " ".join(a.get("verified_protocols", [])) if a else ""
        ptype = "Chat App" if "No public API" in protocols else "API"

    signup_req = b.get("signup_requirement") if b else None
    if ptype == "Local":
        signup_label = "Local — no signup"
    else:
        signup_label = SIGNUP_LABELS.get(signup_req, "See provider page")

    openai_compat = None
    if b and b.get("openai_compatible") is not None:
        openai_compat = bool(b["openai_compatible"])
    elif a:
        openai_compat = any("OpenAI" in p for p in a.get("verified_protocols", []))

    return {
        "slug": (b["slug"] if b else a["slug"]),
        "name": (a["provider"] if a else b["name"]),
        "in_repo": a is not None,
        "in_free_llm_com": b is not None,
        "type": ptype,
        "category": (b.get("category") if b else None),
        "free_tier": (b.get("free_tier") if b else None),
        "signup_requirement": signup_req,
        "signup_label": signup_label,
        "limits_text": limits_text,
        "rate_limit": (b.get("rate_limit") if b else None),
        "daily_limit": (b.get("daily_limit") if b else None),
        "credits": (b.get("credits") if b else None),
        "tagline": (a.get("tagline") if a else None),
        "protocols": (a.get("verified_protocols") if a else []),
        "status_repo": (a.get("status") if a else None),
        "verified_free_llm_com": (b.get("verified") if b else None),
        "models_count_repo": a_models,
        "models_count_free_llm_com": b_models,
        "models_count": max([c for c in (a_models, b_models) if c], default=0),
        "top_models": top_models,
        "models": [
            {
                "id": m.get("id"),
                "name": m.get("name"),
                "context": m.get("context"),
                "vision": bool(m.get("vision")),
                "kind": m.get("kind"),
            }
            for m in b_models_list
        ],
        "max_context_tokens": ctx_tokens,
        "max_context_label": ctx_label,
        "base_url": (a.get("base_url") if a else None) or (b.get("openai_base_url") or b.get("base_url") if b else None),
        "key_url": (a.get("api_key_url") if a else None) or (b.get("key_help_url") if b else None),
        "page_url": (b.get("url") if b else None),
        "website": (b.get("website") if b else None),
        "openai_compatible": openai_compat,
        "anonymous_key": bool(b and b.get("anonymous_key")),
        "needs": (b.get("needs") if b else []),
    }


def load_status_history():
    """Daily repo-status snapshots -> {unified_slug: [{date, status}, ...]}.

    Snapshot slugs are this-repo slugs; map them to unified slugs via ALIASES
    (e.g. groq -> groq-cloud) so history lands on the merged provider cards.
    """
    by_slug = {}
    if HISTORY_DIR.exists():
        for path in sorted(HISTORY_DIR.glob("*.json")):
            try:
                doc = json.loads(path.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                continue
            date = (doc.get("generated_at") or path.stem)[:10]
            for prov in doc.get("providers", []):
                repo_slug = prov.get("slug") or ""
                if not repo_slug or not prov.get("status"):
                    continue
                slug = ALIASES.get(repo_slug, repo_slug)
                by_slug.setdefault(slug, {})[date] = prov["status"]
    return {
        slug: [{"date": d, "status": by_slug[slug][d]} for d in sorted(by_slug[slug])]
        for slug in sorted(by_slug)
    }


def write_overlap(path, meta, matched, a_only, b_only):
    lines = []
    lines.append("# Provider overlap — this repo vs free-llm.com")
    lines.append("")
    lines.append("> **Generated file.** Produced by `scripts/build-unified-data.py` from the")
    lines.append("> repo-root `status.json` (freellm.net sync) and the free-llm.com catalog")
    lines.append("> snapshot in `research/_sources/`. Re-run the script to refresh; do not hand-edit.")
    lines.append("")
    s = meta["stats"]
    lines.append(f"- **Unified providers:** {s['unified_providers']}")
    lines.append(f"- **In both directories:** {s['matched']}")
    lines.append(f"- **Only in this repo (freellm.net sync):** {s['repo_only']}")
    lines.append(f"- **Only on free-llm.com:** {s['free_llm_com_only']}")
    lines.append("")
    lines.append("## In both (matched, incl. slug aliases)")
    lines.append("")
    lines.append("| This repo | free-llm.com | Models (repo) | Models (free-llm.com) |")
    lines.append("| :--- | :--- | ---: | ---: |")
    for a, b in sorted(matched, key=lambda p: p[0]["provider"].lower()):
        alias = "" if a["slug"] == b["slug"] else f" (`{a['slug']}` → `{b['slug']}`)"
        lines.append(
            f"| {a['provider']}{alias} | {b['name']} | {a.get('free_models_count', '—')} | {len(b.get('models') or [])} |"
        )
    lines.append("")
    lines.append("## Only in this repo (freellm.net sync) — keep watching upstream")
    lines.append("")
    lines.append("These providers are tracked by freellm.net/the sync bot but have no entry on free-llm.com:")
    lines.append("")
    for a in sorted(a_only, key=lambda p: p["provider"].lower()):
        tag = f" — {a['tagline']}" if a.get("tagline") else ""
        lines.append(f"- **{a['provider']}** (`{a['slug']}`, {a.get('free_models_count', '?')} models){tag}")
    lines.append("")
    lines.append("## Only on free-llm.com — candidates to add to this repo")
    lines.append("")
    lines.append("free-llm.com (github.com/nejib1/Free-LLM, MIT) lists these providers that the freellm.net")
    lines.append("sync does not. The unified website in `../website/` already includes them; adding them to")
    lines.append("the bot-synced READMEs would have to go upstream as a PR to `open-free-llm-api/awesome-freellm-apis`,")
    lines.append("because the daily sync regenerates the root READMEs/STATUS (see `../README.md`).")
    lines.append("")
    lines.append("| Provider | Type | Signup | Free models |")
    lines.append("| :--- | :--- | :--- | ---: |")
    for b in sorted(b_only, key=lambda p: p["name"].lower()):
        lines.append(
            f"| [{b['name']}]({b.get('url', '')}) | {b.get('type', '—')} | "
            f"{SIGNUP_LABELS.get(b.get('signup_requirement'), '—')} | {len(b.get('models') or [])} |"
        )
    lines.append("")
    lines.append("Related-but-separate entries worth knowing about:")
    lines.append("")
    lines.append("- **Ollama Cloud** (this repo only) vs **Ollama** local runner (free-llm.com only) — same project,")
    lines.append("  hosted API vs local app; kept as separate unified entries.")
    lines.append("- **Z.AI (GLM)** (both) vs **Zhipu BigModel (China)** (free-llm.com only) — international vs China endpoints.")
    lines.append("- **AMD Radeon Cloud** appears in upstream's newest status.json (`amd`, Dec 28) and on free-llm.com")
    lines.append("  as `amd-radeon-cloud-china` — matched via the `amd` → `amd-radeon-cloud-china` alias in `ALIASES`")
    lines.append("  once this fork resyncs from upstream (its Dec 28 status.json also drops Perch AI, Grok (xAI) and Cline).")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
