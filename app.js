/* ─────────────────────────────────────────────────────────────
   AWS Icon Finder — app.js
   Requires: icons-data.js (ICONS_DATA), Fuse.js
───────────────────────────────────────────────────────────── */

// ── i18n strings ──────────────────────────────────────────────
const I18N = {
  en: {
    title: "AWS Icon Finder",
    subtitle: (n) => `Search ${n} icons across all services`,
    placeholder: "Search icons… (e.g. EC2, Lambda, S3, database)",
    typeLabel: "Type:",
    catLabel: "Category:",
    all: "All",
    service: "Services",
    resource: "Resources",
    group: "Groups",
    category: "Categories",
    allCategories: "All Categories",
    noResults: "No icons found",
    loading: "Loading…",
    results: (n) => `${n} icons`,
    copyName: "Copy Name",
    copyPath: "Copy Path",
    download: "Download SVG",
    copied: (what) => `Copied: ${what}`,
    shared: "Shared!",
    shareNotSupported: "Sharing not supported — copied name instead",
    modalMetaService:  (cat) => `Service · ${cat}`,
    modalMetaResource: (cat) => `Resource · ${cat}`,
    modalMetaGroup:    ()    => `Architecture Group`,
    modalMetaCategory: ()    => `Category Icon`,
  },
  ja: {
    title: "AWS アイコン検索",
    subtitle: (n) => `全 ${n} アイコンを検索`,
    placeholder: "アイコンを検索… (例: EC2, Lambda, S3, データベース, セキュリティ)",
    typeLabel: "種別:",
    catLabel: "カテゴリ:",
    all: "すべて",
    service: "サービス",
    resource: "リソース",
    group: "グループ",
    category: "カテゴリ",
    allCategories: "すべてのカテゴリ",
    noResults: "アイコンが見つかりません",
    loading: "読み込み中…",
    results: (n) => `${n} 件`,
    copyName: "名前をコピー",
    copyPath: "パスをコピー",
    download: "SVG をダウンロード",
    copied: (what) => `コピーしました: ${what}`,
    shared: "共有しました！",
    shareNotSupported: "共有未対応のため、名前をコピーしました",
    modalMetaService:  (cat) => `サービス · ${cat}`,
    modalMetaResource: (cat) => `リソース · ${cat}`,
    modalMetaGroup:    ()    => `アーキテクチャ グループ`,
    modalMetaCategory: ()    => `カテゴリアイコン`,
  },
};

// ── State ─────────────────────────────────────────────────────
let lang = "en";
let activeType = "all";
let activeCategory = "";
let searchQuery = "";
let fuse = null;
let currentResults = [];
const PAGE_SIZE = 120;
let rendered = 0;

// ── DOM refs ──────────────────────────────────────────────────
const $  = (id) => document.getElementById(id);
const searchInput   = $("searchInput");
const clearBtn      = $("clearBtn");
const iconGrid      = $("iconGrid");
const emptyState    = $("emptyState");
const resultsMeta   = $("resultsMeta");
const modalOverlay  = $("modalOverlay");
const modal         = $("modal");
const categorySelect = $("categorySelect");

// ── Build Fuse index ──────────────────────────────────────────
function buildFuse(data) {
  return new Fuse(data, {
    keys: [
      { name: "name",     weight: 0.5 },
      { name: "tags",     weight: 0.35 },
      { name: "category", weight: 0.15 },
    ],
    threshold: 0.35,
    includeScore: true,
    minMatchCharLength: 1,
    ignoreLocation: true,
    useExtendedSearch: false,
  });
}

// ── Category select ───────────────────────────────────────────
function buildCategorySelect() {
  const t = I18N[lang];
  const categories = [...new Set(ICONS_DATA.map((i) => i.category))].sort();
  categorySelect.innerHTML =
    `<option value="">${t.allCategories}</option>` +
    categories.map((c) => `<option value="${c}"${c === activeCategory ? " selected" : ""}>${c}</option>`).join("");
}

// ── Filtering & search ────────────────────────────────────────
function getFiltered() {
  let pool = ICONS_DATA;

  // Type filter
  if (activeType !== "all") {
    pool = pool.filter((i) => i.type === activeType);
  }

  // Category filter
  if (activeCategory) {
    pool = pool.filter((i) => i.category === activeCategory);
  }

  // Text search
  if (searchQuery.trim() === "") {
    return pool;
  }

  // Use Fuse on the filtered pool
  const localFuse = searchQuery.trim() && pool.length === ICONS_DATA.length
    ? fuse
    : buildFuse(pool);

  const results = localFuse.search(searchQuery.trim());
  return results.map((r) => r.item);
}

// ── Render ────────────────────────────────────────────────────
function typeClass(type) {
  return { service: "badge-service", resource: "badge-resource", group: "badge-group", category: "badge-category" }[type] || "badge-service";
}
function typeLabel(type) {
  return I18N[lang][type] || type;
}

function renderCard(icon) {
  const card = document.createElement("div");
  card.className = "icon-card";
  card.setAttribute("data-id", icon.id);
  card.title = icon.name;

  const shortName = icon.resourceName
    ? `<em>${icon.resourceName}</em>`
    : "";

  const displayName = icon.serviceName
    ? `<strong>${icon.serviceName}</strong>${shortName}`
    : icon.name;

  card.innerHTML = `
    <span class="icon-type-badge ${typeClass(icon.type)}">${typeLabel(icon.type)}</span>
    <div class="icon-img-wrap">
      <img src="${icon.path}" alt="${icon.name}" loading="lazy" />
    </div>
    <div class="icon-name">${displayName}</div>
    <button class="share-btn" aria-label="Share">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>
        <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
      </svg>
    </button>
  `;

  card.querySelector(".share-btn").addEventListener("click", (e) => shareIcon(icon, e));
  card.addEventListener("click", () => openModal(icon));
  return card;
}

// ── Share ──────────────────────────────────────────────────────
async function shareIcon(icon, e) {
  e.stopPropagation();
  const t = I18N[lang];
  const btn = e.currentTarget;

  if (!navigator.share) {
    navigator.clipboard.writeText(icon.name);
    showToast(t.shareNotSupported);
    return;
  }

  // Show loading state
  btn.disabled = true;
  btn.style.opacity = "0.5";

  try {
    // タグから別名を抽出（名前・カテゴリ・名前の構成単語は除外）
    const nameWords = new Set(icon.name.toLowerCase().split(/\s+/));
    const aliases = (icon.tags || [])
      .filter((tag) => tag !== icon.name && tag !== icon.category && !nameWords.has(tag.toLowerCase()))
      .join(", ");
    const shareText = aliases
      ? `${icon.name} (${icon.category})\n${aliases}`
      : `${icon.name} (${icon.category})`;

    const filename = icon.path.split("/").pop();
    const response = await fetch(icon.path);
    const blob = await response.blob();
    const file = new File([blob], filename, { type: "image/svg+xml" });

    if (navigator.canShare && navigator.canShare({ files: [file] })) {
      // SVG ファイルを直接共有
      await navigator.share({
        files: [file],
        title: `AWS Icon: ${icon.name}`,
        text: shareText,
      });
    } else {
      // ファイル共有非対応 — テキスト + URL にフォールバック
      await navigator.share({
        title: `AWS Icon: ${icon.name}`,
        text: shareText,
        url: window.location.href,
      });
    }
    showToast(t.shared);
  } catch (err) {
    if (err.name !== "AbortError") console.error(err);
  } finally {
    btn.disabled = false;
    btn.style.opacity = "";
    searchInput.focus();
  }
}

function renderGrid(icons, reset = true) {
  if (reset) {
    iconGrid.innerHTML = "";
    rendered = 0;
  }

  if (icons.length === 0) {
    emptyState.style.display = "block";
    resultsMeta.textContent = "";
    return;
  }
  emptyState.style.display = "none";

  const t = I18N[lang];
  resultsMeta.textContent = t.results(icons.length);

  const slice = icons.slice(rendered, rendered + PAGE_SIZE);
  const frag = document.createDocumentFragment();
  for (const icon of slice) {
    frag.appendChild(renderCard(icon));
  }
  iconGrid.appendChild(frag);
  rendered += slice.length;
}

function update() {
  currentResults = getFiltered();
  renderGrid(currentResults);
}

// ── Infinite scroll ───────────────────────────────────────────
function onScroll() {
  if (rendered >= currentResults.length) return;
  const bottom = document.documentElement.scrollTop + window.innerHeight;
  const threshold = document.documentElement.scrollHeight - 300;
  if (bottom >= threshold) {
    renderGrid(currentResults, false);
  }
}

// ── Modal ─────────────────────────────────────────────────────
function openModal(icon) {
  const t = I18N[lang];
  $("modalImg").src = icon.path;
  $("modalImg").alt = icon.name;
  $("modalName").textContent = icon.name;
  $("modalPath").textContent = icon.path;
  $("btnCopyName").textContent = t.copyName;
  $("btnCopyPath").textContent = t.copyPath;
  $("btnDownload").textContent = t.download;
  $("btnDownload").href = icon.path;
  $("btnDownload").setAttribute("download", icon.path.split("/").pop());

  let meta = "";
  if (icon.type === "service")  meta = t.modalMetaService(icon.category);
  if (icon.type === "resource") meta = t.modalMetaResource(icon.category);
  if (icon.type === "group")    meta = t.modalMetaGroup();
  if (icon.type === "category") meta = t.modalMetaCategory();
  $("modalMeta").textContent = meta;

  $("btnCopyName").onclick = () => copyText(icon.name, t);
  $("btnCopyPath").onclick = () => copyText(icon.path, t);

  modalOverlay.classList.add("open");
  document.body.style.overflow = "hidden";
}

function closeModal() {
  modalOverlay.classList.remove("open");
  document.body.style.overflow = "";
}

// ── Clipboard ─────────────────────────────────────────────────
function copyText(text, t) {
  navigator.clipboard.writeText(text).then(() => {
    showToast(t.copied(text.length > 40 ? text.slice(0, 40) + "…" : text));
  });
}

function showToast(msg) {
  const toast = $("copyToast");
  toast.textContent = msg;
  toast.classList.add("show");
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => toast.classList.remove("show"), 2000);
}

// ── Language switch ───────────────────────────────────────────
function applyLang() {
  const t = I18N[lang];
  document.documentElement.lang = lang;
  $("uiTitle").textContent = t.title;
  $("uiSubtitle").textContent = t.subtitle(ICONS_DATA.length);
  searchInput.placeholder = t.placeholder;
  $("uiTypeLabel").textContent = t.typeLabel;
  $("uiCatLabel").textContent = t.catLabel;
  $("uiLoading").textContent = t.loading;
  $("uiNoResults").textContent = t.noResults;
  $("filterAll").textContent  = t.all;
  $("filterSvc").textContent  = t.service;
  $("filterRes").textContent  = t.resource;
  $("filterGrp").textContent  = t.group;
  $("filterCat").textContent  = t.category;
  buildCategorySelect();
}

// ── Event listeners ───────────────────────────────────────────
searchInput.addEventListener("input", () => {
  searchQuery = searchInput.value;
  clearBtn.classList.toggle("visible", searchQuery.length > 0);
  update();
});

clearBtn.addEventListener("click", () => {
  searchInput.value = "";
  searchQuery = "";
  clearBtn.classList.remove("visible");
  searchInput.focus();
  update();
});

// Keyboard shortcut: "/" to focus search
document.addEventListener("keydown", (e) => {
  if (e.key === "/" && document.activeElement !== searchInput) {
    e.preventDefault();
    searchInput.focus();
    searchInput.select();
  }
  if (e.key === "Escape") {
    if (modalOverlay.classList.contains("open")) {
      closeModal();
    } else if (searchQuery) {
      searchInput.value = "";
      searchQuery = "";
      clearBtn.classList.remove("visible");
      update();
    }
  }
});

// Type filter buttons
$("typeFilters").addEventListener("click", (e) => {
  const btn = e.target.closest(".filter-btn[data-type]");
  if (!btn) return;
  document.querySelectorAll(".filter-btn[data-type]").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");
  activeType = btn.dataset.type;
  buildCategorySelect();
  update();
});

// Category select
categorySelect.addEventListener("change", () => {
  activeCategory = categorySelect.value;
  update();
});

// Language buttons
document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    lang = btn.dataset.lang;
    document.querySelectorAll(".lang-btn").forEach((b) => b.classList.toggle("active", b.dataset.lang === lang));
    applyLang();
    update();
  });
});

// Modal close
$("modalClose").addEventListener("click", closeModal);
modalOverlay.addEventListener("click", (e) => {
  if (e.target === modalOverlay) closeModal();
});

// Scroll-based pagination
window.addEventListener("scroll", onScroll, { passive: true });

// ── Init ──────────────────────────────────────────────────────
(function init() {
  // Detect browser language
  const browserLang = (navigator.language || "en").toLowerCase();
  if (browserLang.startsWith("ja")) {
    lang = "ja";
    document.querySelectorAll(".lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === "ja");
    });
  }

  fuse = buildFuse(ICONS_DATA);
  applyLang();
  update();

  // After initial render, focus search
  searchInput.focus();
})();
