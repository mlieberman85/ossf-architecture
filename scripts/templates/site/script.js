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
  // Feature 005 US2: category filter chips. Empty Set = no filter active
  // ("All" chip pressed); a non-empty Set means OR / any-of semantics —
  // records whose `categories` intersect this Set remain visible.
  activeCategories: new Set(),
};

const elements = {
  switcher: document.querySelector(".persona-switcher"),
  categoryFilter: document.querySelector(".category-filter"),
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

// ---------- Hash routing (feature 005 FR-022b) ----------
//
// Two recognised forms:
//   #<persona-value>           — set active persona, no detail dialog
//   #<persona-value>/<id>      — set active persona, open <id>'s detail
//   #artifact/<id>             — open <id>'s detail without changing persona
//                                (research.md Decision 5; reserved token).
// Any other first segment is invalid: render the default persona with no
// detail dialog open.

const ARTIFACT_ROUTE_TOKEN = "artifact";

function routeFromHash() {
  const raw = window.location.hash.slice(1);
  if (!raw) {
    return { persona: DEFAULT_PERSONA, recordId: null, changesPersona: true };
  }
  const [first, recordId] = raw.split("/");
  if (first === ARTIFACT_ROUTE_TOKEN && recordId) {
    return {
      persona: state.activePersona || DEFAULT_PERSONA,
      recordId,
      changesPersona: false,
    };
  }
  const valid = state.data.personas.some((p) => p.value === first);
  if (valid) {
    return { persona: first, recordId: recordId || null, changesPersona: true };
  }
  return { persona: DEFAULT_PERSONA, recordId: null, changesPersona: true };
}

function routeForRecord(record) {
  // Pick the hash route that opens this record's detail panel. Placed
  // records (incl. matrix-placed artifacts per FR-022a) use the persona
  // namespace, picking the first persona alphabetically for byte-stable
  // links. Unplaced records (only artifacts can be unplaced) use the
  // reserved #artifact/<id> namespace.
  const personas = (record.personas || []).map((p) => p.value).sort();
  if (personas.length === 0) {
    return `${ARTIFACT_ROUTE_TOKEN}/${record.id}`;
  }
  return `${personas[0]}/${record.id}`;
}

function setPersonaInHash(value) {
  // Drop any record-id segment when the user explicitly changes persona
  // via the switcher (otherwise the detail dialog would re-open).
  if (window.location.hash !== `#${value}`) {
    window.location.hash = value;
  }
}

function navigateToRecord(record) {
  const next = routeForRecord(record);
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

function recordPassesCategoryFilter(record) {
  // Feature 005 FR-019: OR / any-of semantics. Empty filter shows all
  // records (including those with no `categories` field). A non-empty
  // filter requires at least one of the record's categories to be in
  // the active set; records without `categories` are hidden when any
  // chip is active.
  if (state.activeCategories.size === 0) return true;
  const recCats = record.categories || [];
  if (recCats.length === 0) return false;
  return recCats.some((c) => state.activeCategories.has(c));
}

function renderColumns() {
  const { sdlc_stages, records } = state.data;
  const persona = state.activePersona;

  // Apply persona AND category filter (FR-020 — orthogonal composition).
  const matching = records
    .filter((r) => recordHasPersona(r, persona))
    .filter(recordPassesCategoryFilter);

  if (matching.length === 0) {
    const msg = state.activeCategories.size === 0
      ? "No records carry this persona yet."
      : "No records match the current filter. Toggle a chip to see more.";
    elements.columns.innerHTML = `<p class="empty-persona">${escapeHtml(msg)}</p>`;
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

function renderCategoryFilter() {
  if (!elements.categoryFilter) return;
  elements.categoryFilter.querySelectorAll(".category-button").forEach((btn) => {
    const value = btn.dataset.category;
    const isActive = value === ""
      ? state.activeCategories.size === 0
      : state.activeCategories.has(value);
    btn.setAttribute("aria-pressed", isActive ? "true" : "false");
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
  const isArtifact = record.kind === "artifact";

  const classes = ["cell"];
  if (record.upstream_status === "unknown") classes.push("cell-unknown");
  if (isArtifact) classes.push("cell-artifact");
  if (personaNeedsReview(record, persona) || stageNeedsReview(record, stage)) {
    classes.push("cell-nr-axis");
  }

  let synopsisHtml = "";
  if (expanded) {
    synopsisHtml = renderSynopsis(record, stage, persona);
  }

  const nameMarkup = isArtifact
    ? `<em>${escapeHtml(record.name)}</em><span class="artifact-badge" aria-label="artifact">artifact</span>`
    : escapeHtml(record.name);

  return `
    <div class="${classes.join(" ")}">
      <div class="cell-header">
        <button type="button" class="cell-name" data-record-id="${escapeAttr(record.id)}"
                aria-label="${escapeAttr(record.name)} — open record detail">
          ${nameMarkup}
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
  if (typeof elements.detail.showModal === "function" && !elements.detail.open) {
    elements.detail.showModal();
  } else {
    elements.detail.setAttribute("open", "");
  }
  elements.detail.querySelector(".detail-close").addEventListener("click", closeDetail);
  // Feature 005: clicking a relationship link inside the dialog routes to
  // the target's panel (FR-016, T023). Update the hash so back/forward
  // and copy-link work; openDetail will re-fire from the hashchange.
  elements.detail.querySelectorAll(".relationship-link").forEach((a) => {
    a.addEventListener("click", (ev) => {
      ev.preventDefault();
      const targetId = a.dataset.recordId;
      const target = state.data.records.find((r) => r.id === targetId);
      if (target) navigateToRecord(target);
    });
  });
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

  // Feature 005: categories (when present) and outgoing/incoming
  // relationship sections. Sections are omitted when the record has no
  // edges of that direction so detail panels stay tight.
  const categoriesHtml = (record.categories || []).length
    ? `<h3>Categories</h3><p class="categories-line">${
        record.categories.map((c) => `<span class="category-chip-static">${escapeHtml(categoryDisplay(c))}</span>`).join(" ")
      }</p>`
    : "";

  const outgoingHtml = (record.relationships || []).length
    ? renderRelationshipsSection("Outgoing", record.relationships, "outgoing_display", "target")
    : "";
  const incomingHtml = (record.incoming || []).length
    ? renderRelationshipsSection("Incoming", record.incoming, "incoming_display", "source_id")
    : "";

  // Kind/header line varies across the three kinds.
  let kindLine = "";
  if (record.kind === "project") {
    kindLine = `project · ${escapeHtml(record.upstream_status || "unknown")}`;
  } else if (record.kind === "working-group") {
    kindLine = `working group · ${escapeHtml(record.type || "other")}`;
  } else if (record.kind === "artifact") {
    kindLine = "artifact";
  }

  // Artifacts without placement don't need empty SDLC/persona sections.
  const stagesHtml = (record.sdlc_stages || []).length
    ? `<h3>SDLC stages</h3><ul>${record.sdlc_stages.map(renderAxisItem).join("")}</ul>`
    : "";
  const personasHtml = (record.personas || []).length
    ? `<h3>Personas</h3><ul>${record.personas.map(renderAxisItem).join("")}</ul>`
    : "";

  return `
    <div class="detail-header">
      <h2>${escapeHtml(record.name)}</h2>
      <span class="kind">${kindLine}</span>
      <button type="button" class="detail-close" aria-label="Close detail view">Close</button>
    </div>
    <div class="detail-body">
      ${aliasesHtml}
      <h3>Summary</h3>
      <p>${escapeHtml(record.summary || "")}</p>

      ${categoriesHtml}
      ${stagesHtml}
      ${personasHtml}

      ${stewardshipHtml}

      ${outgoingHtml}
      ${incomingHtml}

      <h3>Sources</h3>
      <ul>${(record.sources || []).map(renderSource).join("")}</ul>
    </div>
  `;
}

function categoryDisplay(value) {
  const found = (state.data.categories || []).find((c) => c.value === value);
  return found ? found.display : value;
}

function relationshipKindDisplay(kind, direction) {
  const found = (state.data.relationship_kinds || []).find((rk) => rk.kind === kind);
  if (!found) return kind;
  return direction === "outgoing_display" ? found.outgoing_display : found.incoming_display;
}

function renderRelationshipsSection(headingLabel, items, displayKey, targetKey) {
  // displayKey: "outgoing_display" or "incoming_display"
  // targetKey:  "target" (outgoing) or "source_id" (incoming)
  const heading = headingLabel === "Outgoing"
    ? "Outgoing relationships"
    : "Incoming relationships";
  const entries = items.map((rel) => {
    const otherId = rel[targetKey];
    const other = state.data.records.find((r) => r.id === otherId);
    const otherName = other ? other.name : otherId;
    const verb = relationshipKindDisplay(rel.kind, displayKey);
    const nr = rel.status === "needs-review";
    const nrTag = nr ? '<span class="nr-tag">needs-review</span>' : "";
    const note = rel.note ? `<span class="note">${escapeHtml(rel.note)}</span>` : "";
    return `
      <li class="relationship-entry${nr ? " needs-review" : ""}">
        <span class="relationship-verb">${escapeHtml(verb)}</span>
        <a href="#${escapeAttr(other ? routeForRecord(other) : "")}" class="relationship-link"
           data-record-id="${escapeAttr(otherId)}">${escapeHtml(otherName)}</a>
        ${nrTag}${note}
      </li>
    `;
  }).join("");
  return `
    <h3>${escapeHtml(heading)}</h3>
    <ul class="relationships-list">${entries}</ul>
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

if (elements.categoryFilter) {
  elements.categoryFilter.addEventListener("click", (ev) => {
    const btn = ev.target.closest(".category-button");
    if (!btn) return;
    const value = btn.dataset.category;
    if (value === "") {
      // "All" chip — clear filter.
      state.activeCategories.clear();
    } else if (state.activeCategories.has(value)) {
      state.activeCategories.delete(value);
    } else {
      state.activeCategories.add(value);
    }
    renderCategoryFilter();
    renderColumns();
  });
}

function applyRoute() {
  const route = routeFromHash();
  // Always render so a direct deep-link like #artifact/<id> on first
  // page load still populates the matrix behind the open dialog.
  const personaChanged = state.activePersona !== route.persona;
  state.activePersona = route.persona;
  if (personaChanged) state.expandedCells.clear();
  renderPersonaSwitcher();
  renderCategoryFilter();
  renderColumns();
  if (route.recordId) {
    openDetail(route.recordId);
  } else {
    closeDetail();
  }
}

window.addEventListener("hashchange", applyRoute);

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
    applyRoute();
  } catch (err) {
    elements.columns.innerHTML =
      `<p class="empty-persona">Failed to load data.json: ${escapeHtml(err.message)}</p>`;
    // eslint-disable-next-line no-console
    console.error(err);
  }
})();
