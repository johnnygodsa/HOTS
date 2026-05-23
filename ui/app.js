const { invoke } = window.__TAURI__.core;

let lang = "zh-tw";
let heroes = [];
let selected = "";
let currentDetail = null;

const heroesEl = document.getElementById("heroes");
const detailEl = document.getElementById("detail");
const searchEl = document.getElementById("search");
const tierModeEl = document.getElementById("tier-mode");
const roleFilterEl = document.getElementById("role-filter");
const frFilterEl = document.getElementById("fr-filter");

function setLang(next) {
  lang = next;
  document.getElementById("lang-tw").classList.toggle("on", lang === "zh-tw");
  document.getElementById("lang-cn").classList.toggle("on", lang === "zh-cn");
  loadHeroes();
}

function uniq(arr) {
  return [...new Set(arr.filter(Boolean))].sort();
}

async function loadHeroes() {
  heroes = await invoke("list_heroes", { lang });
  const roles = uniq(heroes.map(h => h.role));
  const frs = uniq(heroes.map(h => h.franchise));
  roleFilterEl.innerHTML = '<option value="">全部職責</option>' + roles.map(r => `<option>${r}</option>`).join("");
  frFilterEl.innerHTML = '<option value="">全部系列</option>' + frs.map(r => `<option>${r}</option>`).join("");
  renderHeroes();
  if (selected) await loadDetail(selected);
}

function matchFilters(h) {
  const q = searchEl.value.trim().toLowerCase();
  if (q) {
    const t = `${h.name} ${h.key} ${h.role} ${h.franchise}`.toLowerCase();
    if (!t.includes(q)) return false;
  }
  if (roleFilterEl.value && h.role !== roleFilterEl.value) return false;
  if (frFilterEl.value && h.franchise !== frFilterEl.value) return false;
  return true;
}

function tierSortVal(h) {
  const mode = tierModeEl.value;
  if (!mode) return 99;
  const v = h[mode] || "Unranked";
  const order = { S:1, A:2, B:3, C:4, D:5, Unranked:99, "":99 };
  return order[v] ?? 99;
}

function renderHeroes() {
  heroesEl.innerHTML = "";
  const rows = heroes.filter(matchFilters).sort((a,b)=> tierSortVal(a)-tierSortVal(b) || a.name.localeCompare(b.name));
  for (const h of rows) {
    const div = document.createElement("div");
    div.className = `hero ${selected === h.key ? "active" : ""}`;
    const mode = tierModeEl.value;
    const tier = mode ? (h[mode] || "Unranked") : "";
    div.innerHTML = `<div><b>${h.name}</b> ${tier ? `<span class="small">[${tier}]</span>` : ''}</div><div class="small">${h.role} · ${h.franchise}</div>`;
    div.onclick = async () => {
      selected = h.key;
      renderHeroes();
      await loadDetail(h.key);
    };
    heroesEl.appendChild(div);
  }
}

function iconPath(icon) {
  if (!icon) return "";
  return `../heroes-images-master/abilitytalents/${icon}`;
}

function showOverlay(build) {
  document.getElementById("overlay")?.remove();
  const o = document.createElement("div");
  o.id = "overlay";
  o.className = "overlay";
  o.innerHTML = `<span class="close">✕</span><h3>${build.name}</h3>`;
  build.talents.forEach(t => {
    const row = document.createElement("div");
    row.className = "tier";
    row.innerHTML = `
      <div class="row">
        ${t.icon ? `<img class="icon" src="${iconPath(t.icon)}" />` : ""}
        <b>${t.level}</b>：${t.recommended}
      </div>
      <div class="small">${t.situational.join(" / ") || ""}</div>
    `;
    o.appendChild(row);
  });
  document.body.appendChild(o);
  o.querySelector('.close').onclick = () => o.remove();

  let ox=0, oy=0, dragging=false;
  o.addEventListener('mousedown', (e)=>{ dragging=true; ox=e.clientX-o.offsetLeft; oy=e.clientY-o.offsetTop; });
  window.addEventListener('mousemove', (e)=>{ if(!dragging) return; o.style.left=(e.clientX-ox)+'px'; o.style.top=(e.clientY-oy)+'px'; });
  window.addEventListener('mouseup', ()=> dragging=false);
}

async function loadDetail(key) {
  const d = await invoke("get_hero_detail", { key, lang });
  currentDetail = d;
  if (!d) {
    detailEl.textContent = "找不到英雄資料";
    return;
  }
  detailEl.innerHTML = `
    <h1>${d.name}</h1>
    <div class="block"><h3>優點</h3><div>${d.strengths || "-"}</div></div>
    <div class="block"><h3>缺點</h3><div>${d.weaknesses || "-"}</div></div>
    <div class="block"><h3>概述</h3><div>${d.overview || "-"}</div><h3>技巧</h3><div>${d.tips || "-"}</div></div>
  `;

  for (const b of d.builds || []) {
    const block = document.createElement("div");
    block.className = "block";
    const btnId = `ov-${Math.random().toString(36).slice(2)}`;
    block.innerHTML = `<h3>${b.name}</h3><div class="small">${b.description || ""}</div><button id="${btnId}">顯示浮窗</button>`;
    for (const t of b.talents || []) {
      const row = document.createElement("div");
      row.className = "tier";
      row.innerHTML = `
        <div class="row">
          ${t.icon ? `<img class="icon" src="${iconPath(t.icon)}" title="${t.icon}" />` : ""}
          <b>${t.level}</b>：${t.recommended}
        </div>
        <div class="small">情境：${(t.situational || []).join(" / ") || "-"}</div>
      `;
      block.appendChild(row);
    }
    detailEl.appendChild(block);
    block.querySelector(`#${btnId}`).onclick = ()=>showOverlay(b);
  }
}

document.getElementById("lang-tw").onclick = () => setLang("zh-tw");
document.getElementById("lang-cn").onclick = () => setLang("zh-cn");
searchEl.oninput = renderHeroes;
tierModeEl.onchange = renderHeroes;
roleFilterEl.onchange = renderHeroes;
frFilterEl.onchange = renderHeroes;

loadHeroes();
