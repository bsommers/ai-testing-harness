/**
 * In-page GFM Markdown viewer for GitHub Pages.
 * Loads relative .md → marked (GFM) → DOMPurify → #md-body.
 * Deep links: ?doc=purpose.md or #doc=purpose.md
 */
const REPO_RAW =
  "https://raw.githubusercontent.com/bsommers/ai-testing-harness/main/docs/";
const REPO_BLOB =
  "https://github.com/bsommers/ai-testing-harness/blob/main/docs/";

function getDocParam() {
  const q = new URLSearchParams(window.location.search).get("doc");
  if (q) return q;
  const hash = window.location.hash.replace(/^#/, "");
  if (hash.startsWith("doc=")) return decodeURIComponent(hash.slice(4));
  return null;
}

function setDocParam(path) {
  const url = new URL(window.location.href);
  url.searchParams.set("doc", path);
  url.hash = "";
  history.replaceState({}, "", url);
}

function safeDocPath(path) {
  if (!path || path.includes("..") || path.startsWith("/") || path.startsWith("http")) {
    return null;
  }
  if (!path.endsWith(".md")) return null;
  return path;
}

async function ensureLibs() {
  if (!window.marked) {
    await import("https://cdn.jsdelivr.net/npm/marked@12.0.2/lib/marked.esm.js").then((m) => {
      window.marked = m.marked;
      window.marked.setOptions({ gfm: true, breaks: false });
    });
  }
  if (!window.DOMPurify) {
    await import("https://cdn.jsdelivr.net/npm/dompurify@3.1.6/dist/purify.es.mjs").then((m) => {
      window.DOMPurify = m.default;
    });
  }
}

function rewireMdLinks(container) {
  container.querySelectorAll('a[href$=".md"]').forEach((a) => {
    const href = a.getAttribute("href");
    if (!href || href.startsWith("http")) return;
    a.addEventListener("click", (ev) => {
      ev.preventDefault();
      const base = container.dataset.base || "";
      let next = href;
      if (!href.includes("/") && base) {
        // relative to current doc directory
        const parts = base.split("/");
        parts.pop();
        next = [...parts, href].join("/");
      } else if (href.startsWith("./")) {
        const parts = (container.dataset.base || "").split("/");
        parts.pop();
        next = [...parts, href.slice(2)].join("/");
      }
      loadMarkdown(next);
    });
  });
}

export async function loadMarkdown(path) {
  const clean = safeDocPath(path);
  const body = document.getElementById("md-body");
  const title = document.getElementById("md-title");
  const dl = document.getElementById("md-download");
  const gh = document.getElementById("md-github");
  const panel = document.getElementById("md-viewer");
  if (!clean || !body) return;

  await ensureLibs();
  body.dataset.base = clean;
  title.textContent = clean;
  dl.href = clean;
  dl.setAttribute("download", clean.split("/").pop());
  gh.href = REPO_BLOB + clean;
  panel.hidden = false;
  body.innerHTML = "<p class='muted'>Loading…</p>";

  try {
    const res = await fetch(clean, { cache: "no-cache" });
    if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
    const text = await res.text();
    const html = window.marked.parse(text);
    body.innerHTML = window.DOMPurify.sanitize(html, { USE_PROFILES: { html: true } });
    rewireMdLinks(body);
    setDocParam(clean);
    panel.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) {
    body.innerHTML = `<p class="error">Failed to load <code>${clean}</code>: ${err.message}</p>
      <p><a href="${REPO_RAW + clean}" target="_blank" rel="noopener">Try raw.githubusercontent.com</a></p>`;
  }
}

function wireHubCards() {
  document.querySelectorAll("[data-md]").forEach((el) => {
    el.addEventListener("click", (ev) => {
      if (ev.target.closest("a.download-raw")) return;
      ev.preventDefault();
      loadMarkdown(el.getAttribute("data-md"));
    });
  });
}

function wireSearch() {
  const input = document.getElementById("capability-search");
  const pills = document.querySelectorAll("[data-filter]");
  const cards = document.querySelectorAll("[data-cap]");
  if (!input) return;

  const apply = () => {
    const q = input.value.trim().toLowerCase();
    const activePill = document.querySelector("[data-filter].active");
    const cat = activePill ? activePill.getAttribute("data-filter") : "all";
    cards.forEach((card) => {
      const text = card.textContent.toLowerCase();
      const cats = (card.getAttribute("data-cap") || "").split(/\s+/);
      const matchQ = !q || text.includes(q);
      const matchC = cat === "all" || cats.includes(cat);
      card.hidden = !(matchQ && matchC);
    });
  };

  input.addEventListener("input", apply);
  pills.forEach((pill) => {
    pill.addEventListener("click", () => {
      pills.forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      apply();
    });
  });
}

function wireCopy() {
  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const sel = btn.getAttribute("data-copy");
      const el = document.querySelector(sel);
      if (!el) return;
      const text = el.textContent;
      try {
        await navigator.clipboard.writeText(text);
        btn.textContent = "Copied";
        setTimeout(() => (btn.textContent = "Copy"), 1500);
      } catch {
        btn.textContent = "Failed";
      }
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  wireHubCards();
  wireSearch();
  wireCopy();
  const initial = getDocParam();
  if (initial) loadMarkdown(initial);
});
