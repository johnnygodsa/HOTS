const { invoke } = window.__TAURI__.core;

let lang = "zh-tw";
let heroes = [];
let selected = "";
let selectedTierMode = "tier_general";
let selectedRole = "";
let selectedFranchise = "";
let currentDetail = null;
let selectedBuildId = "";
let selectedBuild = null;
const overlaySettings = {
  size: 100,
  opacity: 96,
  background: true,
  border: true,
  title: true,
  compact: false,
};

const heroesEl = document.getElementById("heroes");
const detailEl = document.getElementById("detail");
const searchEl = document.getElementById("search");
const tierFiltersEl = document.getElementById("tier-filters");
const roleFiltersEl = document.getElementById("role-filters");
const frFiltersEl = document.getElementById("fr-filters");
const resultCountEl = document.getElementById("result-count");
const pageSelectEl = document.getElementById("page-select");
const pageDetailEl = document.getElementById("page-detail");
const backBtnEl = document.getElementById("back-btn");
const detailPortraitEl = document.getElementById("detail-portrait");
const detailNameEl = document.getElementById("detail-name");
const detailMetaEl = document.getElementById("detail-meta");
const detailStrengthsEl = document.getElementById("detail-strengths");
const detailWeaknessesEl = document.getElementById("detail-weaknesses");
const iconUrlCache = new Map();
const portraitUrlCache = new Map();

const rolePalette = {
  "坦克": "#4b88ff",
  "斗士": "#f0a544",
  "鬥士": "#f0a544",
  "近战刺客": "#ff7248",
  "近戰刺客": "#ff7248",
  "远程刺客": "#f15b83",
  "遠程刺客": "#f15b83",
  "治疗者": "#42c985",
  "治療者": "#42c985",
  "辅助": "#9b75ef",
  "輔助": "#9b75ef",
};

const roleByHeroKey = new Map();

function esc(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function textBlock(text) {
  const t = colorHeroNames(text);
  return t ? t.replace(/\n/g, "<br>") : "-";
}

function listLines(text) {
  const parts = String(text || "")
    .split(/\n+/)
    .map(x => x.trim())
    .filter(Boolean);
  if (!parts.length) return "<p class=\"empty\">-</p>";
  return parts.map(x => `<p class="line-item">${colorHeroNames(x)}</p>`).join("");
}

function escRegExp(text) {
  return String(text).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function heroNameEntries() {
  return heroes
    .map(h => ({ name: h.name, color: rolePalette[h.role] || "#65e0bf" }))
    .filter(x => x.name && x.name.length >= 2)
    .sort((a, b) => b.name.length - a.name.length);
}

function colorHeroNames(text) {
  const raw = String(text ?? "");
  const names = heroNameEntries();
  if (!raw || !names.length) return esc(raw);
  const byName = new Map(names.map(x => [x.name, x.color]));
  const re = new RegExp(names.map(x => escRegExp(x.name)).join("|"), "g");
  let out = "";
  let last = 0;
  for (const match of raw.matchAll(re)) {
    out += esc(raw.slice(last, match.index));
    const name = match[0];
    out += `<span class="hero-name-inline" style="color:${byName.get(name)}">${esc(name)}</span>`;
    last = match.index + name.length;
  }
  out += esc(raw.slice(last));
  return out;
}

async function invokeCompat(commandCandidates, argCandidates) {
  let lastErr = null;
  for (const cmd of commandCandidates) {
    for (const args of argCandidates) {
      try {
        return await invoke(cmd, args);
      } catch (e) {
        lastErr = e;
      }
    }
  }
  throw lastErr || new Error("invoke failed");
}

function setLang(next) {
  lang = next;
  document.getElementById("lang-tw").classList.toggle("on", lang === "zh-tw");
  document.getElementById("lang-cn").classList.toggle("on", lang === "zh-cn");
  document.getElementById("detail-lang-tw").classList.toggle("on", lang === "zh-tw");
  document.getElementById("detail-lang-cn").classList.toggle("on", lang === "zh-cn");
  selectedRole = "";
  selectedFranchise = "";
  closeOverlay();
  loadHeroes();
}

function uiText(key) {
  const isCn = lang === "zh-cn";
  const dict = {
    openOverlay: isCn ? "点击显示浮窗" : "點擊顯示浮窗",
    selectedOverlay: isCn ? "再次点击关闭浮窗" : "再次點擊關閉浮窗",
    overlaySettings: isCn ? "浮窗设置" : "浮窗設定",
    size: isCn ? "大小" : "大小",
    opacity: isCn ? "透明度" : "透明度",
    background: isCn ? "背景" : "背景",
    border: isCn ? "边框" : "邊框",
    title: isCn ? "标题" : "標題",
    compact: isCn ? "简易模式" : "簡易模式",
    clear: isCn ? "清除" : "清除",
  };
  return dict[key] || key;
}

function uniq(arr) {
  return [...new Set(arr.filter(Boolean))].sort();
}

async function loadHeroes() {
  heroes = await invokeCompat(["list_heroes", "listHeroes"], [{ lang }]);
  roleByHeroKey.clear();
  for (const h of heroes) roleByHeroKey.set(h.key, h.role);
  renderFilters();
  renderHeroes();
  if (selected) await loadDetail(selected);
}

function chip(label, value, active, onClick) {
  const btn = document.createElement("button");
  btn.className = `chip ${active ? "on" : ""}`;
  btn.type = "button";
  btn.textContent = label;
  btn.onclick = onClick;
  btn.dataset.value = value;
  if (rolePalette[label]) btn.style.setProperty("--chip-color", rolePalette[label]);
  return btn;
}

function clearAllFilters() {
  selectedTierMode = "";
  selectedRole = "";
  selectedFranchise = "";
  searchEl.value = "";
  renderFilters();
  renderHeroes();
}

function renderFilters() {
  const tierItems = [
    ["綜合", "tier_general"],
    ["排名", "tier_master"],
    ["單中", "tier_aram"],
    ["快速", "tier_quick_match"],
  ];
  tierFiltersEl.replaceChildren(...tierItems.map(([label, value]) =>
    chip(label, value, selectedTierMode === value, () => {
      selectedTierMode = selectedTierMode === value ? "" : value;
      renderFilters();
      renderHeroes();
    })
  ));

  const roles = [...uniq(heroes.map(h => h.role))];
  roleFiltersEl.replaceChildren(...roles.map((role, idx) =>
    chip(role, role, selectedRole === role, () => {
      selectedRole = selectedRole === role ? "" : role;
      renderFilters();
      renderHeroes();
    })
  ));

  const franchises = uniq(heroes.map(h => h.franchise));
  const franchiseChips = franchises.map(franchise =>
    chip(franchise, franchise, selectedFranchise === franchise, () => {
      selectedFranchise = selectedFranchise === franchise ? "" : franchise;
      renderFilters();
      renderHeroes();
    })
  );
  const clear = chip(uiText("clear"), "__clear_all", false, clearAllFilters);
  clear.classList.add("clear-chip");
  frFiltersEl.replaceChildren(...franchiseChips, clear);
}

function matchFilters(h) {
  const q = searchEl.value.trim().toLowerCase();
  if (q) {
    const t = `${h.name} ${h.key} ${h.role} ${h.franchise}`.toLowerCase();
    if (!t.includes(q)) return false;
  }
  if (selectedRole && h.role !== selectedRole) return false;
  if (selectedFranchise && h.franchise !== selectedFranchise) return false;
  return true;
}

function tierSortVal(h) {
  const mode = selectedTierMode;
  if (!mode) return 99;
  const v = h[mode] || "Unranked";
  const order = { S:1, A:2, B:3, C:4, D:5, Unranked:99, "":99 };
  return order[v] ?? 99;
}

function renderHeroes() {
  heroesEl.innerHTML = "";
  const rows = heroes.filter(matchFilters).sort((a,b)=> tierSortVal(a)-tierSortVal(b) || a.name.localeCompare(b.name));
  resultCountEl.textContent = `${rows.length} / ${heroes.length} 位英雄`;
  if (selectedTierMode) {
    for (const tier of ["S", "A", "B", "C", "D", "Unranked"]) {
      const group = rows.filter(h => (h[selectedTierMode] || "Unranked") === tier);
      if (!group.length) continue;
      renderTierGroup(tier, group);
    }
    return;
  }

  const wrap = document.createElement("div");
  wrap.className = "hero-grid";
  heroesEl.appendChild(wrap);
  for (const h of rows) renderHeroTile(h, wrap);
}

function renderTierGroup(tier, rows) {
  const section = document.createElement("section");
  section.className = `tier-section tier-section-${tier}`;
  section.innerHTML = `
    <div class="tier-header">
      <span class="tier-label tier-${esc(tier)}">${esc(tier === "Unranked" ? "未排名" : tier)}</span>
      <strong>${rows.length} 位英雄</strong>
    </div>
    <div class="hero-grid"></div>
  `;
  heroesEl.appendChild(section);
  const grid = section.querySelector(".hero-grid");
  for (const h of rows) renderHeroTile(h, grid);
}

function renderHeroTile(h, parent) {
  const div = document.createElement("div");
  div.className = `hero ${selected === h.key ? "active" : ""}`;
  const mode = selectedTierMode;
  const tier = mode ? (h[mode] || "Unranked") : "";
  div.style.setProperty("--role-color", rolePalette[h.role] || "#65e0bf");
  div.innerHTML = `
    <div class="portrait-wrap">
      <img class="portrait" alt="${esc(h.name)}" />
      ${tier ? `<span class="rank-pin tier-${esc(tier)}">${esc(tier === "Unranked" ? "?" : tier)}</span>` : ''}
    </div>
    <div class="hero-name">${esc(h.name)}</div>
    <div class="hero-role">${esc(h.role)}</div>
  `;
  div.onclick = async () => {
    selected = h.key;
    renderHeroes();
    await loadDetail(h.key);
    pageSelectEl.classList.remove("on");
    pageDetailEl.classList.add("on");
  };
  parent.appendChild(div);
  loadPortraitInto(div.querySelector(".portrait"), h.key);
}

async function portraitDataUrl(heroKey) {
  if (portraitUrlCache.has(heroKey)) return portraitUrlCache.get(heroKey);
  const url = await invokeCompat(
    ["get_portrait_data_url", "getPortraitDataUrl"],
    [{ hero_key: heroKey }, { heroKey }, { hero_key: heroKey, heroKey }]
  );
  portraitUrlCache.set(heroKey, url || "");
  return url || "";
}

async function loadPortraitInto(imgEl, heroKey) {
  const url = await portraitDataUrl(heroKey);
  if (url) imgEl.src = url;
}

async function iconDataUrl(icon) {
  if (!icon) return "";
  if (iconUrlCache.has(icon)) return iconUrlCache.get(icon);
  const url = await invokeCompat(["get_icon_data_url", "getIconDataUrl"], [{ icon }]);
  iconUrlCache.set(icon, url || "");
  return url || "";
}

async function iconHtml(icon, title = "") {
  const url = await iconDataUrl(icon);
  if (!url) return "";
  return `<img class="icon" src="${url}" title="${esc(title || icon)}" />`;
}

function talentTitle(talent) {
  return [talent?.name, talent?.full_desc || talent?.short_desc].filter(Boolean).join("\n");
}

function tipAttrs(talent) {
  return `data-tip-title="${esc(talent?.name || "")}" data-tip-desc="${esc(talent?.full_desc || talent?.short_desc || "")}"`;
}

async function talentIconHtml(talent, className = "") {
  const url = await iconDataUrl(talent?.icon);
  if (!url) return `<span class="talent-missing-icon ${className}" ${tipAttrs(talent)}></span>`;
  return `<img class="icon talent-icon ${className}" src="${url}" ${tipAttrs(talent)} alt="${esc(talent?.name || "")}" />`;
}

async function closeOverlay() {
  selectedBuildId = "";
  selectedBuild = null;
  await invokeCompat(["hide_build_overlay", "hideBuildOverlay"], [{}]).catch(() => {});
  document.querySelectorAll(".build-card.selected").forEach(el => el.classList.remove("selected"));
  document.querySelectorAll(".build-open-label").forEach(el => {
    el.textContent = uiText("openOverlay");
  });
}

async function showOverlay(build, buildId) {
  const payload = {
    buildId,
    lang,
    name: build.name,
    settings: { ...overlaySettings },
    talents: await Promise.all((build.talents || []).map(async t => ({
      level: t.level,
      recommended: {
        ...t.recommended,
        iconUrl: await iconDataUrl(t.recommended?.icon),
      },
      situational: await Promise.all((t.situational || []).map(async alt => ({
        ...alt,
        iconUrl: await iconDataUrl(alt.icon),
      }))),
    }))),
  };
  await invokeCompat(["show_build_overlay", "showBuildOverlay"], [{ payload }]);
}

function refreshOverlay() {
  if (selectedBuild && selectedBuildId) showOverlay(selectedBuild, selectedBuildId);
}

function overlayControlsHtml() {
  return `
    <section class="guide-card overlay-settings">
      <h3>${uiText("overlaySettings")}</h3>
      <div class="overlay-settings-grid">
        <label>
          <span>${uiText("size")}</span>
          <input id="overlay-setting-size" type="range" min="80" max="140" value="${overlaySettings.size}" />
        </label>
        <label>
          <span>${uiText("opacity")}</span>
          <input id="overlay-setting-opacity" type="range" min="35" max="100" value="${overlaySettings.opacity}" />
        </label>
      </div>
      <div class="overlay-setting-switches">
        <label><input id="overlay-setting-bg" type="checkbox" ${overlaySettings.background ? "checked" : ""} /> ${uiText("background")}</label>
        <label><input id="overlay-setting-border" type="checkbox" ${overlaySettings.border ? "checked" : ""} /> ${uiText("border")}</label>
        <label><input id="overlay-setting-title" type="checkbox" ${overlaySettings.title ? "checked" : ""} /> ${uiText("title")}</label>
        <label><input id="overlay-setting-compact" type="checkbox" ${overlaySettings.compact ? "checked" : ""} /> ${uiText("compact")}</label>
      </div>
    </section>
  `;
}

function bindOverlayControls() {
  const size = document.getElementById("overlay-setting-size");
  const opacity = document.getElementById("overlay-setting-opacity");
  const bg = document.getElementById("overlay-setting-bg");
  const border = document.getElementById("overlay-setting-border");
  const title = document.getElementById("overlay-setting-title");
  const compact = document.getElementById("overlay-setting-compact");
  if (!size) return;
  size.oninput = () => { overlaySettings.size = Number(size.value); refreshOverlay(); };
  opacity.oninput = () => { overlaySettings.opacity = Number(opacity.value); refreshOverlay(); };
  bg.onchange = () => { overlaySettings.background = bg.checked; refreshOverlay(); };
  border.onchange = () => { overlaySettings.border = border.checked; refreshOverlay(); };
  title.onchange = () => { overlaySettings.title = title.checked; refreshOverlay(); };
  compact.onchange = () => { overlaySettings.compact = compact.checked; refreshOverlay(); };
}

async function loadDetail(key) {
  const d = await invokeCompat(["get_hero_detail", "getHeroDetail"], [{ key, lang }]);
  if (!d) {
    detailEl.textContent = "找不到英雄資料";
    return;
  }
  currentDetail = d;
  selectedBuildId = "";
  selectedBuild = null;
  const picked = heroes.find(h => h.key === key);
  const roleColor = rolePalette[picked?.role] || "#65e0bf";
  detailNameEl.textContent = d.name || key;
  detailNameEl.style.color = roleColor;
  detailMetaEl.textContent = picked ? `${picked.role} · ${picked.franchise}` : "";
  detailStrengthsEl.innerHTML = listLines(d.strengths);
  detailWeaknessesEl.innerHTML = listLines(d.weaknesses);
  const p = await portraitDataUrl(key);
  if (p) detailPortraitEl.src = p;

  detailEl.innerHTML = `
    <section class="guide-card tips-card">
      <h3>技巧提示</h3>
      <div class="guide-text">${listLines(d.tips || d.overview)}</div>
    </section>
    ${overlayControlsHtml()}
    <h3 class="section-title">推薦流派</h3>
  `;
  bindOverlayControls();

  for (const [buildIndex, b] of (d.builds || []).entries()) {
    const block = document.createElement("div");
    const buildId = `${key}-${buildIndex}`;
    block.className = "guide-card build-card";
    block.dataset.buildId = buildId;
    block.tabIndex = 0;
    block.setAttribute("role", "button");
    block.innerHTML = `
      <div class="build-head">
        <h3>${esc(b.name)}</h3>
        <span class="build-open-label">${uiText("openOverlay")}</span>
      </div>
      <div class="build-desc">${textBlock(b.description || d.overview)}</div>
    `;
    detailEl.appendChild(block);

    for (const t of b.talents || []) {
      const row = document.createElement("div");
      row.className = "tier";
      const icon = await talentIconHtml(t.recommended, "main-talent-icon");
      const situationalIcons = [];
      for (const alt of t.situational || []) {
        const altIcon = await talentIconHtml(alt, "alt-talent-icon");
        situationalIcons.push(`
          <span class="alt-talent">
            ${altIcon}
            <span class="alt-name">${esc(alt.name)}</span>
          </span>
        `);
      }
      row.innerHTML = `
        <div class="level-pill">${esc(t.level)}</div>
        <div class="row">
          ${icon}
          <b>${esc(t.recommended?.name)}</b>
          <span class="alt-talents">${situationalIcons.join("")}</span>
        </div>
      `;
      block.appendChild(row);
    }

    const toggleBuild = async () => {
      if (selectedBuildId === buildId) {
        await closeOverlay();
        return;
      }
      selectedBuildId = buildId;
      selectedBuild = b;
      document.querySelectorAll(".build-card.selected").forEach(el => el.classList.remove("selected"));
      document.querySelectorAll(".build-open-label").forEach(el => {
        el.textContent = uiText("openOverlay");
      });
      block.classList.add("selected");
      block.querySelector(".build-open-label").textContent = uiText("selectedOverlay");
      await showOverlay(b, buildId);
    };
    block.addEventListener("click", toggleBuild);
    block.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleBuild();
      }
    });
  }
}

document.getElementById("lang-tw").onclick = () => setLang("zh-tw");
document.getElementById("lang-cn").onclick = () => setLang("zh-cn");
document.getElementById("detail-lang-tw").onclick = () => setLang("zh-tw");
document.getElementById("detail-lang-cn").onclick = () => setLang("zh-cn");
searchEl.oninput = renderHeroes;
backBtnEl.onclick = () => {
  pageDetailEl.classList.remove("on");
  pageSelectEl.classList.add("on");
};

const guideTooltipEl = document.createElement("div");
guideTooltipEl.className = "overlay-tooltip guide-tooltip";
guideTooltipEl.hidden = true;
document.body.appendChild(guideTooltipEl);

document.addEventListener("mouseover", event => {
  const target = event.target.closest("#page-detail [data-tip-title]");
  if (!target) return;
  const title = target.dataset.tipTitle || "";
  const desc = target.dataset.tipDesc || "";
  guideTooltipEl.innerHTML = `<strong>${esc(title)}</strong>${desc ? `<p>${esc(desc)}</p>` : ""}`;
  guideTooltipEl.hidden = false;
});

document.addEventListener("mousemove", event => {
  if (guideTooltipEl.hidden) return;
  const gap = 14;
  const maxLeft = window.innerWidth - guideTooltipEl.offsetWidth - 8;
  const maxTop = window.innerHeight - guideTooltipEl.offsetHeight - 8;
  guideTooltipEl.style.left = `${Math.max(8, Math.min(event.clientX + gap, maxLeft))}px`;
  guideTooltipEl.style.top = `${Math.max(8, Math.min(event.clientY + gap, maxTop))}px`;
});

document.addEventListener("mouseout", event => {
  if (!event.target.closest("#page-detail [data-tip-title]")) return;
  guideTooltipEl.hidden = true;
});

loadHeroes();
