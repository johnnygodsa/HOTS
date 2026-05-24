const { invoke } = window.__TAURI__.core;
const { listen } = window.__TAURI__.event;

let currentBuildId = "";

const panelEl = document.getElementById("overlay-panel");
const titleEl = document.getElementById("overlay-title");
const contentEl = document.getElementById("overlay-content");
const dragEl = document.getElementById("overlay-drag");
const tooltipEl = document.getElementById("overlay-tooltip");

const labels = {
  "zh-tw": {
    titleFallback: "流派",
    alternatives: "備選",
  },
  "zh-cn": {
    titleFallback: "流派",
    alternatives: "备选",
  },
};

function esc(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function titleFor(talent) {
  return [talent?.name, talent?.full_desc || talent?.short_desc].filter(Boolean).join("\n");
}

function tipAttrs(talent) {
  return `data-tip-title="${esc(talent?.name || "")}" data-tip-desc="${esc(talent?.full_desc || talent?.short_desc || "")}"`;
}

function applySettings(settings = {}) {
  panelEl.style.setProperty("--overlay-scale", `${Number(settings.size ?? 100) / 100}`);
  panelEl.style.setProperty("--overlay-opacity", `${Number(settings.opacity ?? 96) / 100}`);
  panelEl.classList.toggle("no-bg", settings.background === false);
  panelEl.classList.toggle("no-border", settings.border === false);
  panelEl.classList.toggle("compact", settings.compact === true);
  panelEl.classList.toggle("title-hidden", settings.title === false);
  titleEl.hidden = settings.title === false;
}

function fitWindowToContent() {
  requestAnimationFrame(() => {
    const rect = panelEl.getBoundingClientRect();
    const width = Math.ceil(rect.width) + 2;
    const height = Math.ceil(rect.height) + 2;
    invoke("resize_overlay_to_content", { width, height }).catch(() => {});
  });
}

function render(payload) {
  const lang = payload.lang || "zh-tw";
  const t = labels[lang] || labels["zh-tw"];
  const settings = payload.settings || {};
  currentBuildId = payload.buildId || "";
  titleEl.textContent = payload.name || t.titleFallback;
  document.documentElement.lang = lang === "zh-cn" ? "zh-Hans" : "zh-Hant";

  const rows = (payload.talents || []).map(item => {
    const situational = (item.situational || []).filter(Boolean);
    const recIcon = item.recommended?.iconUrl
      ? `<img class="icon overlay-talent-icon" src="${item.recommended.iconUrl}" ${tipAttrs(item.recommended)} alt="${esc(item.recommended.name)}" />`
      : `<span class="talent-missing-icon overlay-talent-icon" ${tipAttrs(item.recommended)}></span>`;
    const altIcons = situational.map(alt => {
      const icon = alt.iconUrl
        ? `<img class="icon overlay-talent-icon" src="${alt.iconUrl}" ${tipAttrs(alt)} alt="${esc(alt.name)}" />`
        : `<span class="talent-missing-icon overlay-talent-icon" ${tipAttrs(alt)}></span>`;
      return `<span class="overlay-alt-talent">${icon}<span>${esc(alt.name)}</span></span>`;
    }).join("");
    return `
      <article class="overlay-tier">
        <div class="overlay-level" data-level="${esc(String(item.level).replace(/\\D/g, "") || item.level)}">${esc(item.level)}</div>
        <div class="overlay-talent">
          ${recIcon}
          <div class="overlay-talent-text">
            <strong>${esc(item.recommended?.name)}</strong>
            ${situational.length ? `<span class="overlay-alt-separator"></span><span class="overlay-alt-list">${altIcons}</span>` : ""}
          </div>
        </div>
      </article>
    `;
  }).join("");
  contentEl.innerHTML = rows || `<p class="empty">-</p>`;
  applySettings(settings);
  fitWindowToContent();
}

dragEl.addEventListener("mousedown", event => {
  invoke("start_overlay_drag").catch(() => {});
});

panelEl.addEventListener("mousedown", event => {
  if (!panelEl.classList.contains("title-hidden")) return;
  if (event.target.closest("[data-tip-title]")) return;
  invoke("start_overlay_drag").catch(() => {});
});

contentEl.addEventListener("mouseover", event => {
  const target = event.target.closest("[data-tip-title]");
  if (!target) return;
  const title = target.dataset.tipTitle || "";
  const desc = target.dataset.tipDesc || "";
  tooltipEl.innerHTML = `<strong>${esc(title)}</strong>${desc ? `<p>${esc(desc)}</p>` : ""}`;
  tooltipEl.hidden = false;
});

contentEl.addEventListener("mousemove", event => {
  if (tooltipEl.hidden) return;
  const gap = 14;
  const maxLeft = window.innerWidth - tooltipEl.offsetWidth - 8;
  const maxTop = window.innerHeight - tooltipEl.offsetHeight - 8;
  tooltipEl.style.left = `${Math.max(8, Math.min(event.clientX + gap, maxLeft))}px`;
  tooltipEl.style.top = `${Math.max(8, Math.min(event.clientY + gap, maxTop))}px`;
});

contentEl.addEventListener("mouseout", event => {
  if (!event.target.closest("[data-tip-title]")) return;
  tooltipEl.hidden = true;
});

listen("overlay-build", event => render(event.payload || {}));
