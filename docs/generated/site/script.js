// OSSF Architecture Explorer — feature 003 site runtime.
// Plain ES2022, no framework. Static file copied verbatim by the generator.
//
// Responsibilities (US1):
//   - Fetch data.json once.
//   - Render six SDLC-stage columns for the active persona (default: software-producer).
//   - Update on persona-button click and on `hashchange`.
//
// US2 (cell-expand) and US3 (record-detail dialog) land in their own phases
// of the implementation; the scaffolding for both is present here so the
// later phases just fill in handlers without touching state plumbing.

const DEFAULT_PERSONA = "software-producer";

const state = {
  data: null,             // parsed data.json
  activePersona: DEFAULT_PERSONA,
  // Map of "<record-id>::<stage>" → boolean (expanded?)
  expandedCells: new Set(),
};

const elements = {
  switcher: document.querySelector(".persona-switcher"),
  columns: document.getElementById("columns"),
  detail: document.getElementById("record-detail"),
};

// ---------- Data loading ----------

async function loadData() {
  const res = await fetch("data.json");
  if (!res.ok) {
    throw new Error(`failed to fetch data.json: ${res.status}`);
  }
  return res.json();
}

// ---------- Persona resolution ----------

function personaFromHash() {
  // Hash format: #<persona-value>(/<record-id>)?
  const raw = window.location.hash.slice(1);
  if (!raw) return DEFAULT_PERSONA;
  const [persona] = raw.split("/");
  const valid = state.data.personas.some((p) => p.value === persona);
  return valid ? persona : DEFAULT_PERSONA;
}

function setPersonaInHash(value) {
  // Preserve any record-id segment if present (US3's hash format).
  const raw = window.location.hash.slice(1);
  const [, recordId] = raw.split("/");
  const next = recordId ? `${value}/${recordId}` : value;
  if (window.location.hash !== `#${next}`) {
    window.location.hash = next;
  }
}

// ---------- Membership rule (strict transpose per FR-002) ----------

function recordHasPersona(record, personaValue) {
  return (record.personas || []).some((p) => p.value === personaValue);
}

function recordOnStage(record, stageValue) {
  return (record.sdlc_stages || []).some((s) => s.value === stageValue);
}

function personaNeedsReview(record, personaValue) {
  const p = (record.personas || []).find((p) => p.value === personaValue);
  return p ? p.status === "needs-review" : false;
}

function stageNeedsReview(record, stageValue) {
  const s = (record.sdlc_stages || []).find((s) => s.value === stageValue);
  return s ? s.status === "needs-review" : false;
}

// ---------- Cell synopsis lookup (FR-006) ----------

function findSynopsis(record, stageValue, personaValue) {
  return (record.cell_synopses || []).find(
    (cs) => cs.sdlc_stage === stageValue && cs.persona === personaValue,
  ) || null;
}

// ---------- Render ----------

function renderPersonaSwitcher() {
  elements.switcher.querySelectorAll(".persona-button").forEach((btn) => {
    const isActive = btn.dataset.persona === state.activePersona;
    btn.setAttribute("aria-pressed", isActive ? "true" : "false");
  });
}

function renderColumns() {
  const { sdlc_stages, records } = state.data;
  const persona = state.activePersona;

  const matching = records.filter((r) => recordHasPersona(r, persona));
  if (matching.length === 0) {
    elements.columns.innerHTML =
      '<p class="empty-persona">No records carry this persona yet.</p>';
    return;
  }

  const cols = sdlc_stages.map((stage) => {
    const inCol = matching
      .filter((r) => recordOnStage(r, stage))
      .sort((a, b) => a.id.localeCompare(b.id));
    return { stage, records: inCol };
  });

  elements.columns.innerHTML = cols.map(renderColumn).join("");

  // Bind cell-toggle and cell-name handlers (US2 + US3).
  elements.columns.querySelectorAll(".cell-toggle").forEach((btn) => {
    btn.addEventListener("click", () => toggleCell(btn));
  });
  elements.columns.querySelectorAll(".cell-name").forEach((btn) => {
    btn.addEventListener("click", () => openDetail(btn.dataset.recordId));
  });
}

function renderColumn(col) {
  const cellsHtml = col.records.length === 0
    ? '<p class="column-empty">(none)</p>'
    : col.records.map((r) => renderCell(r, col.stage)).join("");
  return `
    <section class="column">
      <h3 class="column-header">${escapeHtml(col.stage)}</h3>
      <div class="column-body">${cellsHtml}</div>
    </section>
  `;
}

function renderCell(record, stage) {
  const persona = state.activePersona;
  const expandKey = `${record.id}::${stage}`;
  const expanded = state.expandedCells.has(expandKey);

  const classes = ["cell"];
  if (record.upstream_status === "unknown") classes.push("cell-unknown");
  if (personaNeedsReview(record, persona) || stageNeedsReview(record, stage)) {
    classes.push("cell-nr-axis");
  }

  let synopsisHtml = "";
  if (expanded) {
    synopsisHtml = renderSynopsis(record, stage, persona);
  }

  return `
    <div class="${classes.join(" ")}">
      <div class="cell-header">
        <button type="button" class="cell-name" data-record-id="${escapeAttr(record.id)}"
                aria-label="${escapeAttr(record.name)} — open record detail">
          ${escapeHtml(record.name)}
        </button>
        <button type="button" class="cell-toggle"
                data-expand-key="${escapeAttr(expandKey)}"
                aria-expanded="${expanded ? "true" : "false"}"
                aria-label="${expanded ? "Collapse" : "Expand"} synopsis for ${escapeAttr(record.name)} on ${escapeAttr(stage)} for ${escapeAttr(persona)}">
          ${expanded ? "▾" : "▸"}
        </button>
      </div>
      ${synopsisHtml}
    </div>
  `;
}

function renderSynopsis(record, stage, persona) {
  const synopsis = findSynopsis(record, stage, persona);

  if (!synopsis) {
    // FR-006 fallback.
    return `
      <div class="cell-synopsis">
        <span class="fallback">(no cell-specific synopsis curated yet)</span>
        <span>${escapeHtml(record.summary || "")}</span>
      </div>
    `;
  }

  const nr = synopsis.status === "needs-review";
  const cls = nr ? "cell-synopsis needs-review" : "cell-synopsis";
  const tag = nr ? '<span class="nr-tag">needs-review</span>' : "";
  const note = nr && synopsis.note
    ? `<span class="note">Inference note: ${escapeHtml(synopsis.note)}</span>`
    : "";

  return `
    <div class="${cls}">
      ${tag}<span>${escapeHtml(synopsis.synopsis)}</span>
      ${note}
    </div>
  `;
}

// ---------- Cell expand (US2) ----------

function toggleCell(btn) {
  const key = btn.dataset.expandKey;
  if (state.expandedCells.has(key)) {
    state.expandedCells.delete(key);
  } else {
    state.expandedCells.add(key);
  }
  renderColumns();
}

// ---------- Record detail dialog (US3) ----------

function openDetail(recordId) {
  const record = state.data.records.find((r) => r.id === recordId);
  if (!record) return;
  elements.detail.innerHTML = renderDetailBody(record);
  if (typeof elements.detail.showModal === "function") {
    elements.detail.showModal();
  } else {
    elements.detail.setAttribute("open", "");
  }
  elements.detail.querySelector(".detail-close").addEventListener("click", closeDetail);
}

function closeDetail() {
  if (typeof elements.detail.close === "function") {
    elements.detail.close();
  } else {
    elements.detail.removeAttribute("open");
  }
}

// Close on Escape (native <dialog> does this, but be defensive).
document.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape" && elements.detail && elements.detail.hasAttribute("open")) {
    closeDetail();
  }
});

function workingGroupDisplayName(wgId) {
  const wg = state.data.records.find((r) => r.id === wgId && r.kind === "working-group");
  return wg ? wg.name : wgId;
}

function renderDetailBody(record) {
  const aliasesHtml = (record.aliases || []).length
    ? `<p><em>Also known as:</em> ${record.aliases.map(escapeHtml).join(", ")}</p>`
    : "";

  const stewardshipHtml = record.kind === "project"
    ? renderStewardship(record)
    : "";

  return `
    <div class="detail-header">
      <h2>${escapeHtml(record.name)}</h2>
      <span class="kind">${record.kind === "project" ? "project · " + escapeHtml(record.upstream_status || "unknown") : "working group · " + escapeHtml(record.type || "other")}</span>
      <button type="button" class="detail-close" aria-label="Close detail view">Close</button>
    </div>
    <div class="detail-body">
      ${aliasesHtml}
      <h3>Summary</h3>
      <p>${escapeHtml(record.summary || "")}</p>

      <h3>SDLC stages</h3>
      <ul>${(record.sdlc_stages || []).map(renderAxisItem).join("")}</ul>

      <h3>Personas</h3>
      <ul>${(record.personas || []).map(renderAxisItem).join("")}</ul>

      ${stewardshipHtml}

      <h3>Sources</h3>
      <ul>${(record.sources || []).map(renderSource).join("")}</ul>
    </div>
  `;
}

function renderAxisItem(item) {
  const tagClass = item.status === "needs-review" ? "axis-tag nr" : "axis-tag";
  const note = item.note ? ` — ${escapeHtml(item.note)}` : "";
  return `<li><span class="${tagClass}">${escapeHtml(item.value)}</span>${note}</li>`;
}

function renderStewardship(record) {
  const ref = record.stewarded_by;
  const status = record.stewarded_by_status;
  const note = record.stewarded_by_note ? ` — ${escapeHtml(record.stewarded_by_note)}` : "";
  const tagClass = status === "needs-review" ? "axis-tag nr" : "axis-tag";
  const display = ref === "unknown" ? "unknown" : workingGroupDisplayName(ref);
  return `
    <h3>Stewarded by</h3>
    <p><span class="${tagClass}">${escapeHtml(display)}</span>${note}</p>
  `;
}

function renderSource(s) {
  const url = s.url || "";
  const retrieved = s.retrieved ? ` <em>(retrieved ${escapeHtml(s.retrieved)})</em>` : "";
  return `<li><a href="${escapeAttr(url)}" rel="noreferrer noopener" target="_blank">${escapeHtml(url)}</a>${retrieved} — ${escapeHtml(s.description || "")}</li>`;
}

// ---------- Persona switcher click handler ----------

elements.switcher.addEventListener("click", (ev) => {
  const btn = ev.target.closest(".persona-button");
  if (!btn) return;
  setPersonaInHash(btn.dataset.persona);
});

window.addEventListener("hashchange", () => {
  state.activePersona = personaFromHash();
  state.expandedCells.clear();
  renderPersonaSwitcher();
  renderColumns();
});

// ---------- HTML escaping helpers ----------

function escapeHtml(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function escapeAttr(s) {
  return escapeHtml(s).replaceAll('"', "&quot;");
}

// ---------- Bootstrap ----------

(async () => {
  try {
    state.data = await loadData();
    state.activePersona = personaFromHash();
    renderPersonaSwitcher();
    renderColumns();
  } catch (err) {
    elements.columns.innerHTML =
      `<p class="empty-persona">Failed to load data.json: ${escapeHtml(err.message)}</p>`;
    // eslint-disable-next-line no-console
    console.error(err);
  }
})();
