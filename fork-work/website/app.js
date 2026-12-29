/* Unified directory renderer — data comes from data.js (build-unified-data.py). */
(function () {
  "use strict";
  var META = window.UNIFIED_META || {};
  var PROVIDERS = window.UNIFIED_PROVIDERS || [];
  var HISTORY = window.UNIFIED_STATUS_HISTORY || {};
  var BY_SLUG = {};
  PROVIDERS.forEach(function (p) { BY_SLUG[p.slug] = p; });
  var stats = META.stats || {};

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* ---- hero stats + snapshot note ---- */
  function fillStats() {
    $("st-unified").textContent = stats.unified_providers != null ? stats.unified_providers : "—";
    var repo = (META.sources || []).find(function (s) { return s.id === "repo"; }) || {};
    var flc = (META.sources || []).find(function (s) { return s.id === "free-llm.com"; }) || {};
    $("st-repo").textContent = repo.providers != null ? repo.providers : "—";
    $("st-flc").textContent = flc.providers != null ? flc.providers : "—";
    $("st-both").textContent = stats.matched != null ? stats.matched : "—";
    $("st-local").textContent = stats.local_tools != null ? stats.local_tools : "—";
    $("snapshot-note").textContent =
      "Snapshots merged: this repo " + (repo.snapshot || "?") + " (" + (repo.models || "?") + " models) · free-llm.com " +
      (flc.snapshot || "?") + " (" + (flc.models || "?") + " models) · " +
      stats.matched + " in both · " + stats.repo_only + " repo-only · " + stats.free_llm_com_only + " free-llm.com-only";
  }

  /* ---- badges ---- */
  function sourceBadge(p) {
    if (p.in_repo && p.in_free_llm_com) return '<span class="badge b-both">In both</span>';
    if (p.in_repo) return '<span class="badge b-repo">This repo</span>';
    return '<span class="badge b-flc">free-llm.com</span>';
  }
  function signupBadge(p) {
    var cls = "b-signup-mid", label = p.signup_label || "See provider page";
    if (p.type === "Local") { cls = "b-signup-ok"; }
    else if (p.signup_requirement === "no") { cls = "b-signup-ok"; }
    else if (p.signup_requirement === "credit_card") { cls = "b-signup-hard"; label = "Card required"; }
    else if (p.signup_requirement === "registration") { cls = "b-signup-mid"; }
    return '<span class="badge ' + cls + '">' + esc(label) + "</span>";
  }

  function statusBadge(p) {
    if (!p.status_repo) return "";
    var cls = p.status_repo === "Operational" ? "b-signup-ok"
      : p.status_repo === "Degraded" ? "b-signup-mid"
      : p.status_repo === "Offline" ? "b-signup-hard" : "b-type";
    return '<span class="badge ' + cls + '">● ' + esc(p.status_repo) + "</span>";
  }

  function sparkline(p) {
    var pts = HISTORY[p.slug] || [];
    if (pts.length < 2) return "";
    var yOf = { Operational: 4, Degraded: 12, Offline: 20 };
    var coords = pts.map(function (pt, i) {
      var y = yOf[pt.status] != null ? yOf[pt.status] : 12;
      return ((i * 72) / (pts.length - 1)).toFixed(1) + "," + y;
    }).join(" ");
    var op = pts.filter(function (pt) { return pt.status === "Operational"; }).length;
    var range = pts[0].date + " \u2192 " + pts[pts.length - 1].date;
    return '<div class="history-row"><svg width="72" height="24" viewBox="0 0 72 24" aria-hidden="true"><title>' +
      esc(range) + '</title><polyline points="' + coords + '" fill="none" stroke="#6d28d9" stroke-width="2" stroke-linejoin="round"/></svg>' +
      "<span>" + pts.length + " status checks \u00b7 " + op + "/" + pts.length + " operational</span></div>";
  }

  /* ---- card ---- */
  function card(p) {
    var titleLink = p.page_url || p.website || p.key_url;
    var h = '<article class="card' + (PINNED.indexOf(p.slug) !== -1 ? " pinned" : "") + '"><div style="display:flex;justify-content:space-between;gap:10px;align-items:flex-start">';
    h += "<h3>" + (titleLink ? '<a href="' + esc(titleLink) + '" target="_blank" rel="noopener">' + esc(p.name) + " ↗</a>" : esc(p.name)) + "</h3></div>";
    h += '<div class="badges">' + sourceBadge(p);
    if (p.type) h += '<span class="badge b-type">' + esc(p.type) + "</span>";
    h += signupBadge(p) + statusBadge(p);
    if (p.free_tier === "trial_credits") h += '<span class="badge b-trial">Trial credits only</span>';
    if (p.openai_compatible) h += '<span class="badge b-type">OpenAI-compatible</span>';
    if (p.anonymous_key) h += '<span class="badge b-signup-ok">Works without an account</span>';
    h += "</div>";

    if (p.limits_text) h += '<p class="limits">' + esc(p.limits_text) + "</p>";
    else if (p.tagline) h += '<p class="tagline">' + esc(p.tagline) + "</p>";

    if (p.top_models && p.top_models.length) {
      var shown = p.top_models.slice(0, 3);
      var extra = p.models_count - shown.length;
      h += '<p class="models-label">Top free models</p><div class="model-chips">';
      shown.forEach(function (m) { h += "<span>" + esc(m) + "</span>"; });
      if (extra > 0) h += "<span>+" + extra + " more</span>";
      h += "</div>";
    }

    h += '<div class="card-meta">';
    var countNote = "";
    if (p.in_repo && p.in_free_llm_com && p.models_count_repo !== p.models_count_free_llm_com) {
      countNote = ' <span title="Repo vs free-llm.com counts">(repo ' + p.models_count_repo + " · flc " + p.models_count_free_llm_com + ")</span>";
    }
    h += "<span><strong>" + esc(p.models_count || 0) + "</strong> free models" + countNote + "</span>";
    if (p.max_context_label) h += "<span>Up to <strong>" + esc(p.max_context_label) + "</strong> context</span>";
    h += "</div>" + sparkline(p);

    h += '<div class="actions">';
    if (p.page_url) h += '<a class="btn primary" href="' + esc(p.page_url) + '" target="_blank" rel="noopener">Provider page</a>';
    if (p.key_url && p.key_url !== p.page_url) h += '<a class="btn" href="' + esc(p.key_url) + '" target="_blank" rel="noopener">Get API key ↗</a>';
    if (p.website && p.website !== p.page_url) h += '<a class="btn" href="' + esc(p.website) + '" target="_blank" rel="noopener">Website ↗</a>';
    var pinnedNow = PINNED.indexOf(p.slug) !== -1;
    h += '<button type="button" class="btn compare-btn' + (pinnedNow ? " on" : "") + '" data-compare="' + esc(p.slug) + '"' +
      (!pinnedNow && PINNED.length >= 3 ? " disabled" : "") + ">" + (pinnedNow ? "\u2713 Pinned" : "\uff0b Compare") + "</button>";
    h += "</div></article>";
    return h;
  }

  /* ---- compare tray (pin up to 3 providers) ---- */
  var PINNED = [];
  function bySlug(slug) { return BY_SLUG[slug] || null; }
  function sourceText(p) {
    if (p.in_repo && p.in_free_llm_com) return "In both directories";
    if (p.in_repo) return "This repo only";
    return "free-llm.com only";
  }
  function tierText(p) {
    if (p.free_tier === "trial_credits") return "Trial credits only" + (p.category ? " (" + p.category + ")" : "");
    if (p.free_tier === "truly_free") return "Renewing free tier" + (p.category ? " (" + p.category + ")" : "");
    return p.category || "\u2014";
  }
  function toggleCompare(slug) {
    var i = PINNED.indexOf(slug);
    if (i !== -1) PINNED.splice(i, 1);
    else if (PINNED.length < 3) PINNED.push(slug);
    else return;
    renderTray();
    renderCompare();
    render();
  }
  function renderTray() {
    var tray = $("compare-tray");
    tray.hidden = PINNED.length === 0;
    document.body.style.paddingBottom = PINNED.length ? "96px" : "";
    if (PINNED.length) {
      $("tray-label").textContent = "Pin " + PINNED.length + "/3: " +
        PINNED.map(function (s) { var p = bySlug(s); return p ? p.name : s; }).join(" \u00b7 ");
    }
  }
  function renderCompare() {
    var sec = $("compare");
    if (!PINNED.length) { sec.hidden = true; return; }
    var items = PINNED.map(bySlug).filter(Boolean);
    var rows = [
      ["Source", function (p) { return esc(sourceText(p)); }],
      ["Type", function (p) { return esc(p.type || "\u2014"); }],
      ["Signup", function (p) { return esc(p.signup_label || "\u2014"); }],
      ["Free tier", function (p) { return esc(tierText(p)); }],
      ["Limits", function (p) { return esc(p.limits_text || p.rate_limit || p.tagline || "\u2014"); }],
      ["Free models", function (p) {
        var t = String(p.models_count || 0);
        if (p.in_repo && p.in_free_llm_com && p.models_count_repo !== p.models_count_free_llm_com) {
          t += " (repo " + p.models_count_repo + " \u00b7 free-llm.com " + p.models_count_free_llm_com + ")";
        }
        return esc(t);
      }],
      ["Top models", function (p) { return esc((p.top_models || []).join(", ") || "\u2014"); }],
      ["Max context", function (p) { return esc(p.max_context_label || "\u2014"); }],
      ["Repo status", function (p) { return esc(p.in_repo ? (p.status_repo || "\u2014") : "Not in repo snapshot"); }],
      ["OpenAI-compatible", function (p) { return p.openai_compatible == null ? "\u2014" : (p.openai_compatible ? "Yes" : "No"); }],
      ["Base URL", function (p) { return p.base_url ? "<code>" + esc(p.base_url) + "</code>" : "\u2014"; }],
      ["Links", function (p) {
        var a = "";
        if (p.page_url) a += '<a class="btn primary" href="' + esc(p.page_url) + '" target="_blank" rel="noopener">Provider page</a> ';
        if (p.key_url && p.key_url !== p.page_url) a += '<a class="btn" href="' + esc(p.key_url) + '" target="_blank" rel="noopener">Get key \u2197</a> ';
        if (p.website && p.website !== p.page_url) a += '<a class="btn" href="' + esc(p.website) + '" target="_blank" rel="noopener">Website \u2197</a>';
        return a || "\u2014";
      }]
    ];
    var h = "<table><thead><tr><th>Attribute</th>";
    items.forEach(function (p) {
      h += '<th><div class="cmp-head"><span>' + esc(p.name) + '</span><button type="button" data-compare-remove="' + esc(p.slug) + '" aria-label="Remove ' + esc(p.name) + '">\u00d7</button></div></th>';
    });
    h += "</tr></thead><tbody>";
    rows.forEach(function (r) {
      h += '<tr><td class="cmp-attr">' + esc(r[0]) + "</td>";
      items.forEach(function (p) { h += "<td>" + r[1](p) + "</td>"; });
      h += "</tr>";
    });
    h += "</tbody></table>";
    $("compare-wrap").innerHTML = h;
    sec.hidden = false;
  }

  /* ---- filtering ---- */
  var state = { q: "", src: "all", type: "all", signup: "all", sort: "curated", openaiOnly: false };

  function matches(p) {
    if (state.src === "both" && !(p.in_repo && p.in_free_llm_com)) return false;
    if (state.src === "repo" && !(p.in_repo && !p.in_free_llm_com)) return false;
    if (state.src === "flc" && !(!p.in_repo && p.in_free_llm_com)) return false;
    if (state.type !== "all" && p.type !== state.type) return false;
    if (state.signup === "local") { if (p.type !== "Local") return false; }
    else if (state.signup !== "all" && p.signup_requirement !== state.signup) return false;
    if (state.openaiOnly && !p.openai_compatible) return false;
    if (state.q) {
      var hay = (p.name + " " + ((p.top_models || []).join(" ") + " " + (p.models || []).map(function (m) { return (m.name || "") + " " + (m.id || "") + " " + (m.kind || ""); }).join(" ")) + " " + (p.tagline || "") + " " + (p.limits_text || "") + " " + (p.type || "")).toLowerCase();
      if (hay.indexOf(state.q.toLowerCase()) === -1) return false;
    }
    return true;
  }

  function render() {
    var list = PROVIDERS.filter(matches);
    if (state.sort === "name") list.sort(function (a, b) { return a.name.localeCompare(b.name); });
    else if (state.sort === "models") list.sort(function (a, b) { return (b.models_count || 0) - (a.models_count || 0); });
    else if (state.sort === "context") list.sort(function (a, b) { return (b.max_context_tokens || 0) - (a.max_context_tokens || 0); });
    /* "curated" keeps build order: in-both first, then repo-only, then free-llm.com-only */

    $("grid").innerHTML = list.map(card).join("");
    $("empty").hidden = list.length !== 0;
    $("result-count").textContent = "Showing " + list.length + " of " + PROVIDERS.length + " providers";
  }

  /* ---- wire up controls ---- */
  fillStats();
  $("q").addEventListener("input", function (e) { state.q = e.target.value.trim(); render(); });
  $("source-chips").addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-src]");
    if (!btn) return;
    state.src = btn.dataset.src;
    Array.prototype.forEach.call($("source-chips").children, function (b) { b.classList.toggle("on", b === btn); });
    render();
  });
  $("type-sel").addEventListener("change", function (e) { state.type = e.target.value; render(); });
  $("signup-sel").addEventListener("change", function (e) { state.signup = e.target.value; render(); });
  $("sort-sel").addEventListener("change", function (e) { state.sort = e.target.value; render(); });
  $("openai-only").addEventListener("change", function (e) { state.openaiOnly = e.target.checked; render(); });

  $("grid").addEventListener("click", function (e) {
    var b = e.target.closest("button[data-compare]");
    if (b) toggleCompare(b.dataset.compare);
  });
  $("compare-wrap").addEventListener("click", function (e) {
    var b = e.target.closest("button[data-compare-remove]");
    if (b) toggleCompare(b.dataset.remove);
  });
  $("tray-view").addEventListener("click", function () {
    $("compare").scrollIntoView({ behavior: "smooth" });
  });
  $("tray-clear").addEventListener("click", function () {
    PINNED.length = 0;
    renderTray();
    renderCompare();
    render();
  });

  renderTray();
  renderCompare();
  render();
})();
