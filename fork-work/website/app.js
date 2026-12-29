(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);

  // Escape everything that comes from the data files before it goes into HTML.
  const esc = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));

  const TIER_LABEL = {
    truly_free: ["Renewable / permanent", "green"],
    trial_credits: ["Trial credits", "amber"],
  };
  const SIGNUP_LABEL = {
    registration: "Free account",
    no: "No card",
    phone_verification: "Phone number",
    credit_card: "Credit card",
  };
  const STATUS_CLASS = { Operational: "green", Degraded: "amber", Offline: "red", Unverified: "gray" };

  let catalog = null;

  function fmt(n) {
    return n === null || n === undefined ? "–" : Number(n).toLocaleString("en-US");
  }

  function renderStats() {
    const s = catalog.summary;
    const stats = [
      [s.unique_providers, "providers across both sites"],
      [s.free_llm_models, "free models in free-llm.com"],
      [s.freellm_free_models, "free models tracked on freellm.net"],
      [s.no_card, "providers needing no card or phone"],
      [s.in_both, "providers listed on both sites"],
    ];
    $("#stats").innerHTML = stats
      .map(([n, label]) => `<div class="stat"><b>${fmt(n)}</b><span>${esc(label)}</span></div>`)
      .join("");
  }

  function matchesFilters(p) {
    const q = $("#q").value.trim().toLowerCase();
    const tier = $("#tier").value;
    const signup = $("#signup").value;
    const source = $("#source").value;

    if (q) {
      const hay = [p.name, p.base_url, ...(p.models || [])].join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }
    if (tier === "truly_free" && p.free_tier !== "truly_free") return false;
    if (tier === "trial_credits" && p.free_tier !== "trial_credits") return false;
    if (tier === "none" && p.free_tier) return false;

    if (signup === "nocard" && !["registration", "no"].includes(p.signup)) return false;
    if (signup === "phone" && p.signup !== "phone_verification") return false;
    if (signup === "card" && p.signup !== "credit_card") return false;

    if (source === "both" && p.sources.length !== 2) return false;
    if (source === "free-llm.com" && !p.sources.includes("free-llm.com")) return false;
    if (source === "freellm.net" && !p.sources.includes("freellm.net")) return false;
    return true;
  }

  function sortProviders(list) {
    const mode = $("#sort").value;
    const copy = [...list];
    if (mode === "models") {
      copy.sort((a, b) => (b.model_count || (b.status?.free_models ?? 0)) - (a.model_count || (a.status?.free_models ?? 0)) || a.name.localeCompare(b.name));
    } else if (mode === "status") {
      const rank = (p) => (p.status ? { Operational: 0, Degraded: 1, Offline: 3, Unverified: 2 }[p.status.label] ?? 4 : 5);
      copy.sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name));
    } else {
      copy.sort((a, b) => a.name.localeCompare(b.name));
    }
    return copy;
  }

  function providerCard(p) {
    const sourceBadges = p.sources
      .map((s) => `<span class="badge gray">${esc(s)}</span>`)
      .join("");
    const tier = TIER_LABEL[p.free_tier];
    const tierBadge = tier ? `<span class="badge ${tier[1]}">${esc(tier[0])}</span>` : "";
    const signupBadge = p.signup ? `<span class="badge">${esc(SIGNUP_LABEL[p.signup] || p.signup)}</span>` : "";
    const statusBadge = p.status
      ? `<span class="badge ${STATUS_CLASS[p.status.label] || "gray"}">freellm.net: ${esc(p.status.label)}</span>`
      : "";

    const limits = p.rate_limit || p.daily_limit || "Not published";
    const credits = p.credits ? `${p.credits}${p.credits_duration ? " (" + p.credits_duration + ")" : ""}` : null;
    const freeModels = p.model_count || p.status?.free_models || 0;

    const base = p.base_url
      ? `<span class="url">${esc(p.base_url)}</span><button class="copy" data-copy="${esc(p.base_url)}" type="button">Copy</button>`
      : "–";

    const statusLine = p.status
      ? `${fmt(p.status.free_models)} free models · probes ${fmt(p.status.probe_ok)} ok / ${fmt(p.status.probe_failing)} failing${p.status.max_context ? " · up to " + fmt(p.status.max_context) + " ctx" : ""}`
      : "Not on freellm.net status page";

    const links = [];
    if (p.links.free_llm) links.push(`<a href="${esc(p.links.free_llm)}" target="_blank" rel="noopener">free-llm.com ↗</a>`);
    if (p.links.freellm_net) links.push(`<a href="${esc(p.links.freellm_net)}" target="_blank" rel="noopener">freellm.net ↗</a>`);
    if (p.key_help_url) links.push(`<a href="${esc(p.key_help_url)}" target="_blank" rel="noopener">Get a key ↗</a>`);

    const models = p.models && p.models.length
      ? `<div class="models">${p.models.map(esc).join(" · ")}${p.model_count > p.models.length ? " …" : ""}</div>`
      : "";

    return `
      <article class="card">
        <div class="card-head">
          <h3>${esc(p.name)}</h3>
        </div>
        <div class="badges">${sourceBadges}${tierBadge}${signupBadge}${statusBadge}</div>
        <dl class="kv">
          <dt>Free limits</dt><dd>${esc(limits)}</dd>
          ${credits ? `<dt>Credits</dt><dd>${esc(credits)}</dd>` : ""}
          <dt>Free models</dt><dd>${fmt(freeModels)}</dd>
          <dt>OpenAI-compatible</dt><dd>${p.openai_compatible ? "Yes" : "No / unknown"}</dd>
          <dt>Base URL</dt><dd>${base}</dd>
        </dl>
        ${models}
        <p class="models">${esc(statusLine)}</p>
        <div class="links">${links.join("")}</div>
      </article>`;
  }

  function renderProviders() {
    const list = sortProviders(catalog.providers.filter(matchesFilters));
    $("#count").textContent = `Showing ${list.length} of ${catalog.providers.length} providers`;
    $("#grid").innerHTML = list.length
      ? list.map(providerCard).join("")
      : `<p class="empty">No provider matches these filters. Try clearing the search.</p>`;
  }

  function renderGuides() {
    const groups = {};
    for (const g of catalog.guides) (groups[g.group] ||= []).push(g);
    $("#guideGroups").innerHTML = Object.entries(groups)
      .map(([group, items]) => `
        <div class="card guide-group">
          <h4>${esc(group)}</h4>
          <ul>${items.map((g) => `<li><a href="${esc(g.url)}" target="_blank" rel="noopener">${esc(g.title)} ↗</a></li>`).join("")}</ul>
        </div>`)
      .join("");
  }

  function renderApps() {
    $("#apps-grid").innerHTML = catalog.apps
      .map((a) => {
        const slug = a.folder.split("/").pop();
        return `
          <a class="card" href="https://github.com/nejib1/Free-LLM/tree/main/apps/${esc(slug)}" target="_blank" rel="noopener">
            <div class="badges"><span class="badge blue">${esc(a.type)}</span></div>
            <h3>${esc(a.name)}</h3>
            <p>${esc(a.what)}</p>
          </a>`;
      })
      .join("");
  }

  function bindEvents() {
    for (const id of ["#q", "#tier", "#signup", "#source", "#sort"]) {
      $(id).addEventListener(id === "#q" ? "input" : "change", renderProviders);
    }
    $("#grid").addEventListener("click", (e) => {
      const btn = e.target.closest("button.copy");
      if (!btn) return;
      navigator.clipboard?.writeText(btn.dataset.copy).then(() => {
        btn.textContent = "Copied";
        setTimeout(() => (btn.textContent = "Copy"), 1200);
      });
    });
  }

  async function init() {
    const res = await fetch("data/catalog.json", { cache: "no-store" });
    catalog = await res.json();
    renderStats();
    renderProviders();
    renderGuides();
    renderApps();
    bindEvents();
    $("#generated").textContent =
      `Catalog built ${new Date(catalog.generated_at).toUTCString()}. ` +
      `free-llm.com data: ${catalog.sources.free_llm.updated_at}. ` +
      `freellm.net data: ${catalog.sources.freellm_net.updated_at}.`;
  }

  init().catch((err) => {
    $("#grid").innerHTML = `<p class="empty">Could not load data/catalog.json: ${esc(err.message)}</p>`;
  });
})();
