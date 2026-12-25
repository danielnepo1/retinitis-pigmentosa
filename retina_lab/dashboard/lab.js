"use strict";
const $ = (q) => document.querySelector(q);
const main = $("main"),
  modal = $("dialog");
const pages = {
  bench: ["Bench", "microscope"],
  projects: ["Projects", "folders"],
  experiments: ["Experiments", "flask-conical"],
  analyses: ["Analyses", "chart-no-axes-combined"],
  notebook: ["Notebook", "notebook-text"],
};
const icons = {
  "Sample preparation": "pipette",
  "Culture and organoids": "blend",
  Proteins: "scan",
  Microscopy: "microscope",
  Metabolism: "activity",
  "Genomics and RNA": "dna",
  Electrophysiology: "activity",
  "Retinal imaging": "scan-eye",
  "Functional vision": "orbit",
  "Scientific computing": "cpu",
  "Preparação de amostras": "pipette",
  "Cultura e organoides": "blend",
  Proteínas: "scan",
  Microscopia: "microscope",
  Metabolismo: "activity",
  "Genômica e RNA": "dna",
  Eletrofisiologia: "activity",
  "Imagem retiniana": "scan-eye",
  "Visão funcional": "orbit",
  "Computação científica": "cpu",
};
const names = {
  trafego: "Trafficking",
  sinal: "Signaling",
  abundancia: "Abundance",
  A: "ATP",
  N: "NAD+ fraction",
  marcador: "Marker",
  sobrevivencia: "Survival",
  cenario: "Scenario",
  scenario: "Scenario",
  rival: "Rival",
  controle: "Control",
  control: "Control",
};
const labels = { A: "Rhodopsin", B: "Energy", C: "Glia" };
const colors = {
  cenario: "#00897b",
  scenario: "#00897b",
  controle: "#637289",
  control: "#637289",
  rival: "#8657c9",
};
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const fmt = (n) =>
  n == null ? "—" : n.toLocaleString("en-US", { maximumFractionDigits: 5 });
const icon = (name) =>
  `<svg class="ic" aria-hidden="true"><use href="icons.svg#${name}"/></svg>`;
const btn = (text, action, img = "arrow-right", cl = "btn", id = "") =>
  `<button class="${cl}" data-action="${action}" data-id="${id}">${img ? icon(img) : ""}${text}</button>`;
const go = (text, path) =>
  `<a class="link" href="#${path}">${text} ${icon("arrow-right")}</a>`;
const displayKeys = {
  atlas: "atlas",
  estrutura: "structure",
  hipoteses: "hypotheses",
  registro: "registry",
  idua: "idua",
  recuperacao: "recovery",
  proposicao: "proposition",
  fase4: "phase4",
  edicao_inicial: "initial_edition",
  estado: "status",
  escopo_ou_entrada_minima: "scope_or_minimum_input",
  fonte: "source",
  lacuna: "gap",
  discriminacao: "discrimination",
  dados: "data",
  economia: "savings",
  reproducao: "reproduction",
  controle: "control",
  cenario: "scenario",
  rival: "rival",
  abundancia: "abundance",
  dobramento: "folding",
  trafego: "trafficking",
  sinal: "signal",
  marcador: "marker",
  sobrevivencia: "survival",
  grupo: "group",
  versao: "version",
  evidencia: "evidence",
  causa: "cause",
  durabilidade: "durability",
  seguranca: "safety",
  replicacao: "replication",
  abrangencia: "scope",
  motivo: "rationale",
  benigna: "benign",
  incerta: "uncertain",
  conflito: "conflict",
  rp_ampla: "rp_broad",
  rp_estrita: "rp_strict",
  serie: "series",
  matrizes_rna: "rna_matrices",
  genes_por_matriz: "genes_per_matrix",
  nucleos_total: "total_nuclei",
  marcadores_epr_bilaterais: "bilateral_rpe_markers",
  controles_regionais_na_direcao_publicada: "regional_controls_in_published_direction",
  deteccao_bilateral_idua: "bilateral_idua_detection",
  vies_regional_consistente_idua: "consistent_regional_idua_bias",
  melhoras_hipoteticas_entre_nao_avaliados: "hypothetical_improvements_among_unevaluated",
  total_tarefas: "total_tasks",
  ambos_min: "both_min",
  ambos_max: "both_max",
  diferenca_min_pp: "difference_min_pp",
  diferenca_max_pp: "difference_max_pp",
  trocas: "substitutions",
  posições: "positions",
  contrastes: "contrasts",
  ganho: "gain",
  "resíduo médio": "mean_residual",
  abundância: "abundance",
  Transferência: "Transfer",
  "Scott por posição": "Scott by position",
  "Scott por segmento": "Scott by segment",
  "Sensibilidade posterior com margens": "Later sensitivity with margins",
  "Quadrantes T e sinal, corte 0,70": "T and signal quadrants, cutoff 0.70",
  "Regra T ≥ 0,70 implica sinal ≥ 0,70 em Scott": "Rule T ≥ 0.70 implies signal ≥ 0.70 in Scott",
  "Referências históricas": "Historical references",
  "Mesmo teste com fundo descontado": "Same test with background subtracted",
  "Fase 3 • tráfego médio por grupo": "Phase 3 • mean trafficking by group",
  "Fase 4 • superfície Apo, MAE log10": "Phase 4 • Apo surface, MAE log10",
  "Fase 5 • superfície +Ret/Apo, MAE log2": "Phase 5 • +Ret/Apo surface, MAE log2",
  "Ganho B − M3 no dirigido": "Gain B − M3 in the directed panel",
  "Ganho ao incluir delta YC-001, IC95 nominal": "Gain from including delta YC-001, nominal 95% CI",
  IC95_nominal_arquivado: "archived_nominal_CI95",
};
const displayValues = {
  controle: "control",
  cenario: "scenario",
  INCONCLUSIVO: "INCONCLUSIVE",
  inconclusiva: "inconclusive",
  reproduzida: "reproduced",
  contradita: "contradicted",
};
const present = (value) => {
  if (Array.isArray(value)) return value.map(present);
  if (value && typeof value === "object") {
    const out = {};
    for (const [key, item] of Object.entries(value)) {
      const name = displayKeys[key] || key;
      out[Object.hasOwn(out, name) ? key : name] = present(item);
    }
    return out;
  }
  return displayValues[value] ?? value;
};
const raw = (title, data) =>
  `<details><summary>${title}</summary><pre>${esc(JSON.stringify(present(data), null, 2))}</pre></details>`;
const statusTag = (status) => {
  const s = {
    BLOQUEADO: "BLOCKED",
    SINTÉTICO: "SYNTHETIC",
    EXPLORATÓRIO: "EXPLORATORY",
    REANÁLISE: "REANALYSIS",
    INCONCLUSIVO: "INCONCLUSIVE",
    INCONCLUSIVE: "INCONCLUSIVE",
  }[status] ?? status;
  return `<span class="status ${s === "BLOCKED" ? "block" : s === "SYNTHETIC" ? "syn" : ""}">${esc(s[0] + s.slice(1).toLowerCase())}</span>`;
};
const section = (title, right = "") =>
  `<div class="section"><h2>${title}</h2>${right}</div>`;
const head = (title, subtitle, right = "") =>
  `<div class="topline"><div><h1>${title}</h1><p>${subtitle}</p></div>${right}</div>`;
const factorNames = { lacuna: "Gap", discriminacao: "Discrimination", dados: "Data", economia: "Savings", reproducao: "Reproducibility" };
const dl = (pairs) =>
  `<dl>${Object.entries(pairs)
    .map(([k, v]) => `<dt>${esc(factorNames[k] || k)}</dt><dd>${esc(v ?? "Undefined")}</dd>`)
    .join("")}</dl>`;
const newButton = () => btn("New experiment", "design", "plus");
let db,
  timer,
  filter = "All",
  version = 0,
  queue = [],
  busy = false;
const keys = ["A", "B", "C"];
const notify = (message) => {
  clearTimeout(timer);
  $("#toast").textContent = message;
  timer = setTimeout(() => ($("#toast").textContent = ""), 4600);
};
async function api(route = "", body) {
  const options = body
    ? {
        method: "POST",
        headers: { "X-Retina-English": "1", "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }
    : { headers: { "X-Retina-English": "1" } };
  const response = await fetch("/api" + route, options);
  const data = await response.json();
  if (!response.ok) throw Error(data.error || "Run failed");
  return data;
}
function fail(error) {
  if (modal.open) $(".error").textContent = error.message;
  else notify(error.message);
}
function openDialog(title, html) {
  modal.innerHTML = `<div class="topline"><h2 id="modal-title">${title}</h2><button aria-label="Close" data-action="close" class="iconBtn">${icon("x")}</button></div>${html}<p role="alert" class="error"></p>`;
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
}
function hero() {
  return `<section class="hero">
    <svg viewBox="0 0 1152 268" preserveAspectRatio="xMaxYMid slice" fill="none" stroke="#b4fff7" stroke-width=".8" aria-hidden="true">
      <g opacity=".45"><circle cx="840" cy="136" r="271"/><circle cx="840" cy="136" r="289" stroke-dasharray="2 8"/>
      <path d="M534 63h16m-8-8v16M557 209h16m-8-8v16M1039 94h16m-8-8v16M710 155h36m-18-18v36"/>
      <circle cx="728" cy="155" r="33" stroke-dasharray="3 3"/><circle cx="728" cy="155" r="9"/></g>
      <g opacity=".85"><circle cx="896" cy="125" r="35"/><circle cx="896" cy="125" r="43" stroke-dasharray="1 4" stroke-width="3"/>
      <path d="M921 101l48-48h69m-333 125-37 37h-59"/><circle cx="1038" cy="53" r="3" fill="white"/><circle cx="609" cy="215" r="3" fill="white"/></g>
    </svg>
    <div class="label"><i class="led"></i>Active project</div>
    <h1>Retinitis pigmentosa</h1>
    <div class="stats"><span>${icon("dna")}${keys.length} research areas</span><span>${icon("microscope")}${db.instruments.filter((i) => i.operational).length} active instruments</span><span>${icon("database")}${db.ledger.registro.length} records</span></div>
    <div class="actions">${btn("New experiment", "design", "plus", "btn light")}<a class="btn ghost" href="#projects">View project ${icon("arrow-up-right")}</a></div>
  </section>`;
}
function cards() {
  return `<div class="grid">${keys
    .map(
      (k) => `
  <button class="card" data-action="line" data-id="${k}" style="--accent:var(--${{ A: "teal", B: "blue", C: "violet" }[k]})">
    <img alt="" class="art" src="${k}.webp"><span class="tag">Experiment ${k}</span>
    <div><h3>${db.lines[k].title} ${icon("arrow-up-right")}</h3>
    <p>${db.lines[k].hypothesis}</p>
    <span class="meta">${icon("microscope")}${db.protocols[k].instrument_ids.length} instruments <b>·</b> ${icon("file-text")}Protocol v1.0</span></div>
  </button>`,
    )
    .join("")}</div>`;
}
function instruments() {
  const search = $("#search").value.toLowerCase();
  const list = db.instruments.filter(
    (i) =>
      (filter === "All" ||
        (filter === "Active" && i.operational) ||
        (filter === "Blocked" && !i.operational)) &&
      (i.name + " " + i.station + " " + i.observable)
        .toLowerCase()
        .includes(search),
  );
  $("#catalog").innerHTML =
    list
      .map(
        (i) => `<button class="listRow" data-action="device" data-id="${i.id}">
    <span class="symbol">${icon(icons[i.station] || "microscope")}</span><div><strong>${i.name}</strong><small>${i.station}</small></div>
    ${statusTag(i.status)}${icon("chevron-right")}</button>`,
      )
      .join("") || '<div class="pad">No instruments found.</div>';
}
function bench() {
  main.innerHTML =
    hero() +
    section("Research areas", go("View experiments", "experiments")) +
    cards() +
    section(
      "Virtual instruments",
      `<div class="tabs">${["All", "Active", "Blocked"].map((f) => btn(f, "filter", "", f === filter ? "active" : "", f)).join("")}</div>`,
    ) +
    `<div class="filters"><input id="search" type="search" aria-label="Search instruments" placeholder="Search instruments or stations"></div><div class="panel" id="catalog"></div>
   <p style="margin-top:14px"><small>Conceptual illustrations. Find the computing station and the queue under Experiments.</small></p>`;
  $("#search").oninput = instruments;
  instruments();
}
function device(id) {
  const i = db.instruments.find((item) => item.id === id);
  const key = keys.find((k) => db.protocols[k].instrument_ids.includes(id));
  let action = "";
  if (key)
    action = btn(
      "Configure experiment " + key,
      "design",
      "settings-2",
      "btn",
      key,
    );
  else if (i.operational)
    action = `<a class="btn" href="#analyses/${{ rous: "A", ratio: "B", rna: "C" }[id]}">View reanalysis ${icon("arrow-right")}</a>`;
  openDialog(
    i.name,
    `${statusTag(i.status)}<p>${i.station}</p>
   ${
     i.operational
       ? dl({
           Observable: names[i.observable] || i.observable,
           Unit: i.unit,
           Capacity: i.capacity + (key ? " samples" : " records"),
           Resolution: i.resolution,
           Range: i.dynamic_range?.join(" to "),
           "Limit of detection": i.lod,
           "Maximum error": i.uncertainty,
           "Virtual duration": i.duration
             ? i.duration + " shift per batch"
             : "File input",
         })
       : ""
   }
   <strong>${i.operational ? "Source and configuration" : "Activation requirement"}</strong><p style="overflow-wrap:anywhere">${i.source}</p>${action}`,
  );
}
function evidence(k) {
  const line = db.lines[k];
  return `<p><strong>${line.hypothesis}</strong></p>${dl({ "Supporting evidence": line.support, "Contrary evidence": line.against, Gap: line.missing })}
    <div class="actions">${btn("Configure simulation", "design", "settings-2", "btn", k)}${go("View reanalysis", "analyses/" + k)}</div>`;
}
function projects() {
  main.innerHTML =
    head(
      "Retinitis pigmentosa",
      "Active project · Evidence and hypotheses from Phases 1–5",
      newButton(),
    ) +
    keys
      .map(
        (k) =>
          `<article class="panel pad"><h3>${k} · ${db.lines[k].title}</h3>${evidence(k)}</article>`,
      )
      .join("") +
    section("Next investigations") +
    `<div class="panel pad"><p>Research priority out of 30 points. Each factor scores 0–3. A higher savings score indicates lower cost. The score does not measure efficacy.</p>${raw("Weights in the sum", db.weights)}
   ${db.planner.map((r) => `<details><summary>${r.score}/30 · ${r.title}</summary><p>${statusTag(r.status)} ${r.reason}</p>${dl(r.factors)}</details>`).join("")}</div>` +
    section("Earlier hypotheses") +
    `<div class="panel pad">${db.ledger.hipoteses.map((h) => `<details><summary>${h.id}</summary><p>${h.motivo}</p><small>PMID · ${h.pmids}</small></details>`).join("")}</div>`;
}
function design(k = "A", p = null) {
  p = p || db.protocols[k];
  openDialog(
    "New experiment",
    `<form id="design">
    <label>Research area<select id="key">${keys.map((id) => `<option value="${id}" ${k === id ? "selected" : ""}>${id} · ${db.lines[id].title}</option>`).join("")}</select></label>
    ${statusTag("SYNTHETIC")}<p>${p.research_question}</p>
    ${k === "B" ? `<label>Mechanism<select id="mech">${["M0 · Simple", "M1 · Carbon", "M2 · Redox", "M3 · Combined", "M4 · Capacity"].map((v, i) => `<option value="M${i}" ${p.mechanism === "M" + i ? "selected" : ""}>${v}</option>`).join("")}</select></label>` : ""}
    <label>${p.intervention_or_parameter_change.name} (0 to ${k === "B" ? "1" : "0.5"})<input id="strength" type="number" step="any" min="0" max="${k === "B" ? 1 : 0.5}" required value="${p.intervention_or_parameter_change.strength}"></label>
    <div class="duo"><label>Virtual replicates<input type="number" min="2" max="32" id="replicas" value="${p.resource_budget.replicas}" required></label>
    <label>Seed<input type="number" min="0" max="2147483647" id="seed" value="${p.seed}" required></label></div>
    <label>Observations in virtual time
    <select id="schedule">${[...new Set([p.observation_schedule.join(","), "0,1,2,3,4", "0,2,4", "0,4"])].map((x) => `<option value="${x}">${x.split(",").join(" · ")} τ</option>`).join("")}</select></label>
    <small>Matched control · ${p.instrument_ids.length} instruments</small>
    <div class="tip">${p.falsification_criterion} Replicates do not increase the real sample size.</div>
    <details><summary>Fixed plan and parameters</summary><pre id="frozen"></pre></details>
    <button class="btn" type="submit">${icon("play")}Run simulation</button>
    </form>`,
  );
  function protocol() {
    const draft = structuredClone(p);
    draft.observation_schedule = $("#schedule").value.split(",").map(Number);
    draft.seed = +$("#seed").value;
    draft.resource_budget.replicas = +$("#replicas").value;
    draft.intervention_or_parameter_change.strength = +$("#strength").value;
    if (k === "B") draft.mechanism = $("#mech").value;
    return draft;
  }
  $("#key").onchange = (e) => design(e.target.value);
  $("#design").oninput = () =>
    ($("#frozen").textContent = JSON.stringify(protocol(), null, 2));
  $("#design").oninput();
  $("#design").onsubmit = (e) => {
    e.preventDefault();
    queue.push(protocol());
    modal.close();
    processQueue();
  };
}
// Send the original protocol, not its display translation. The engine checks
// all fixed fields, including scientific text, for exact equality.
let sourceProtocols;
async function sourceProtocol(draft) {
  if (!sourceProtocols) {
    const response = await fetch("/api", { cache: "no-store" });
    if (!response.ok) throw new Error("Could not retrieve original protocols.");
    sourceProtocols = (await response.json()).protocols;
  }
  const p = structuredClone(sourceProtocols[draft.model_id]);
  p.seed = draft.seed;
  p.resource_budget.replicas = draft.resource_budget.replicas;
  p.intervention_or_parameter_change.strength =
    draft.intervention_or_parameter_change.strength;
  p.observation_schedule = draft.observation_schedule;
  if (draft.model_id === "B") p.mechanism = draft.mechanism;
  return p;
}
async function processQueue() {
  location.hash = "experiments";
  if (busy) {
    experiments();
    return;
  }
  busy = true;
  let last;
  while (queue.length) {
    experiments();
    try {
      last = await api("/run", await sourceProtocol(queue[0]));
      db.history = await api("/history");
    } catch (e) {
      fail(e);
    }
    queue.shift();
  }
  busy = false;
  if (location.hash === "#experiments") {
    if (last) location.hash = "experiments/" + last.manifest.id;
    else experiments();
  }
}
const stamp = (h) =>
  new Date(h.utc).toLocaleString("en-US", {
    dateStyle: "short",
    timeStyle: "short",
  });
const config = (p) =>
  `${p.model_id === "B" ? p.mechanism + " · " : ""}Δ ${fmt(p.intervention_or_parameter_change.strength)} · ${p.resource_budget.replicas} replicates · ${p.observation_schedule.length} steps · Seed ${p.seed}`;
function history() {
  return `<div class="panel">${
    db.history
      .map(
        (
          h,
        ) => `<a class="listRow" href="#experiments/${h.id}"><img class="mini" alt="" src="${h.protocol.model_id}.webp">
  <div><strong>${db.lines[h.protocol.model_id].title}</strong><small>${config(h.protocol)}</small><small>${stamp(h)} · ${h.id.slice(0, 10)}</small></div>${statusTag(h.completed ? "COMPLETED" : "PAUSED")}${icon("chevron-right")}</a>`,
      )
      .join("") ||
    '<div class="pad"><h3>No recorded runs</h3><p>Configure a scenario to start your local history.</p>' +
      newButton() +
      "</div>"
  }</div>`;
}
function experiments() {
  main.innerHTML =
    head(
      "Experiments",
      "Synthetic simulations with versioned protocols.",
      newButton(),
    ) +
    `<div class="panel pad"><div class="row">${icon("cpu")}<strong>Run queue</strong> ${statusTag(queue.length ? "RUNNING" : "IDLE")}</div><p>One job at a time · Up to 32 replicates · 1,024 readings per job</p>
   ${queue.map((p, i) => `<p>${i ? "Queued" : "Running"} · ${db.lines[p.model_id].title} · ${config(p)}</p>`).join("")}</div>` +
    section("Simulation history") +
    history() +
    section("Available protocols") +
    cards();
}
function plot(job, obs) {
  const p = job.manifest.protocol;
  const rows = job.analysis.series.filter((r) => r.observable === obs);
  const X = (t) => 52 + t * 126,
    Y = (y) => 236 - y * 211;
  const lines = p.comparison_groups
    .map((g) => {
      const series = rows.filter((r) => r.group === g);
      const point = (r, k) => X(r.time) + "," + Y(r[k]);
      return series
        .map((r) => {
          const prev = series.find((x) => x.time === r.time - 1);
          return `<g fill="${colors[g]}">${
            prev
              ? `<polygon opacity=".16" points="${point(prev, "low")} ${point(prev, "high")} ${point(r, "high")} ${point(r, "low")}"/>
       <path stroke="${colors[g]}" stroke-width="2.5" d="M${point(prev, "mean")} L${point(r, "mean")}"/>`
              : ""
          }
       <circle r="4" cx="${X(r.time)}" cy="${Y(r.mean)}"><title>${names[g]} · τ=${r.time} · ${fmt(r.mean)} [${fmt(r.low)}, ${fmt(r.high)}] · n=${r.n}</title></circle></g>`;
        })
        .join("");
    })
    .join("");
  $("#plot").innerHTML =
    `<svg class="chart" role="img" aria-label="Mean and empirical interval for ${names[obs]} in arbitrary units" viewBox="0 0 592 280">
    ${[0, 1, 2, 3, 4]
      .map(
        (t) => `<path d="M52 ${Y(t / 4)}H556" stroke="#d8e4e6"/>
      <g fill="#59707b" font-size="14"><text x="36" y="${Y(t / 4) + 4}" text-anchor="end">${fmt(t / 4)}</text>
      <text x="${X(t)}" y="260" text-anchor="middle">${t} τ</text></g>`,
      )
      .join("")}${lines}</svg>
    <div class="legend">${p.comparison_groups.map((g) => `<span><i style="background:${colors[g]}"></i>${names[g]}</span>`).join("")}</div>
    <small>Means and empirical 95% intervals in a.u. · Virtual time τ. Gaps indicate unavailable or censored readings.</small>
    <details><summary>Readings by step</summary><div class="scroll"><table><thead><tr><th>Group</th><th>τ</th><th>Mean</th><th>2.5%</th><th>97.5%</th><th>n</th></tr></thead><tbody>
    ${rows.map((r) => `<tr><td>${names[r.group]}</td><td>${r.time}</td><td>${fmt(r.mean)}</td><td>${fmt(r.low)}</td><td>${fmt(r.high)}</td><td>${r.n}</td></tr>`).join("")}</tbody></table></div></details>`;
}
async function result(uid, token) {
  const job = await api("/result/" + uid);
  if (token !== version) return;
  const p = job.manifest.protocol,
    k = p.model_id,
    a = job.analysis;
  const others = db.history.filter(
    (h) => h.id !== uid && h.completed && h.protocol.model_id === k,
  );
  main.innerHTML =
    `<div class="actions" style="margin-bottom:20px">${go("Experiments", "experiments")}${statusTag("SYNTHETIC")}<code>${uid.slice(0, 12)}</code></div>` +
    head(
      db.lines[k].title,
      config(p),
      `<div class="actions">${btn("Edit configuration", "edit", "settings-2", "btn neutral", uid)}
    ${btn(job.completed ? "Replay" : "Resume", job.completed ? "replay" : "resume", "rotate-ccw", "btn", uid)}</div>`,
    );
  if (!a) {
    main.innerHTML += `<p>Checkpoint at τ = ${job.events.at(-1).time}. Analysis will be available after the last step.</p>`;
    return;
  }
  main.innerHTML += `<div class="duo split"><article class="panel pad"><div class="result" style="margin-top:0"><h3>Observations</h3>
    <select id="obs" aria-label="Observable">${Object.keys(a.contrasts)
      .map(
        (x) =>
          `<option value="${x}" ${x === a.endpoint ? "selected" : ""}>${names[x]}</option>`,
      )
      .join("")}</select></div><div id="plot"></div></article>
    <article class="panel pad" style="margin-top:0"><h3>${a.decision}</h3><p>${p.research_question}</p><strong>Final Δ · Scenario minus ${k === "C" ? "rival" : "control"}</strong>
    ${dl(Object.fromEntries(Object.entries(a.contrasts).map(([key, v]) => [names[key], v.n ? `${fmt(v.mean)} [${fmt(v.low)}, ${fmt(v.high)}] · n=${v.n}` : "No valid pairs"])))}
    <div class="tip">${a.interpretation} ${p.falsification_criterion}</div>${go("Check against evidence", "analyses/" + k)}</article></div>
    ${section("Compare configurations")}<div class="panel pad">
    ${
      others.length
        ? `<label>Second run<select id="other">${others.map((h) => `<option value="${h.id}">${config(h.protocol)} · ${h.id.slice(0, 8)}</option>`).join("")}</select></label>
    ${btn("Compare", "compare", "git-compare-arrows", "btn", uid)}<div id="diff"></div>`
        : `<p>Run another configuration in this research area to compare final contrasts.</p>${btn("Create variation", "edit", "plus", "btn neutral", uid)}`
    }</div>
    ${section("Run record", `<a class="btn neutral" href="/api/export/${uid}.zip" download="retina-${uid.slice(0, 10)}.zip">${icon("download")} Export package</a>`)}
    <div class="panel pad"><p>${job.events.length} steps · ${job.clock} virtual shifts · ${job.readings.length} readings</p>
    ${raw("Frozen protocol", p)}${raw("Events and dependencies", job.events)}${raw("Measurements and quality control", job.readings)}
    ${raw("Identity, environment and hashes", { ...job.manifest, sha256: job.sha256 })}</div>`;
  $("#obs").onchange = (e) => plot(job, e.target.value);
  plot(job, a.endpoint);
}
async function analyses(k, token) {
  const data = await api("/evidence/" + k);
  if (token !== version) return;
  const maxima = {};
  for (const m of data.metrics)
    maxima[m.unit] = Math.max(maxima[m.unit] || 0, Math.abs(m.value));
  main.innerHTML =
    head(
      "Analyses",
      "Exploratory reanalyses of published data. Each unit uses a separate scale.",
    ) +
    `<div class="tabs" style="margin-bottom:18px">${keys.map((id) => btn(labels[id], "analysis", "", k === id ? "active" : "", id)).join("")}</div>
    <div class="panel pad"><div class="row"><h2>${db.lines[k].title}</h2>${statusTag("EXPLORATORY")}</div>
    <p>${esc(data.summary)}</p>
    <div class="bars">${data.metrics
      .map((m) => {
        const scale = Number(m.scale ?? maxima[m.unit]);
        const width = Number.isFinite(scale) && scale > 0 ? (100 * Math.abs(m.value)) / scale : 0;
        return `<span>${esc(m.label)}</span><div><i style="width:${width}%;background:${m.value < 0 ? "#9269cb" : "var(--teal)"}"></i></div><strong>${fmt(m.value)}<br><small>${esc(m.unit)}</small></strong>`;
      })
      .join("")}</div>
    <small>Bars show magnitude by unit. Purple indicates a negative value. Lower absolute error is better.</small>
    ${section("Limitations and negative results")}
    <ul>${data.limitations.map((l) => `<li>${esc(l)}</li>`).join("")}</ul>
    <div class="tip">${db.lines[k].missing}</div>
    ${raw("Controls, predictions and uncertainty", data.details)}${raw("Reader and verified sources", { ...data.reader, hashes: data.dataset_hashes })}
    <div class="actions">${btn("Recalculate analysis", "analysis", "rotate-ccw", "btn neutral", k)}${btn("Simulate scenario", "design", "play", "btn", k)}</div></div>`;
}
function notebook() {
  main.innerHTML =
    head(
      "Lab notebook",
      "Protocols, references and local history",
      go("View analyses", "analyses"),
    ) +
    `<div class="panel pad"><h3>Retina Lab Engine · ${db.version}</h3><p>Evidence base · <code>${db.base}</code></p>
    ${keys.map((k) => raw(k + " · " + db.lines[k].title + " · v1.0", db.protocols[k])).join("")}</div>` +
    section("Evidence registry") +
    `<div class="panel pad"><input type="search" id="lookup" aria-label="Filter records" placeholder="Filter by gene, study or status"><div id="records"></div>
    ${raw("Mutation atlas and structural references", { genes: db.ledger.atlas, structure: db.ledger.estrutura })}
    ${raw("IDUA · RPE and coverage", db.ledger.idua)}
    ${raw("PIONEER · limits of agreement", db.ledger.recuperacao)}</div>` +
    section("History") +
    history();
  $("#lookup").oninput = () => {
    const records = db.ledger.registro.filter((r) =>
      JSON.stringify(r)
        .toLowerCase()
        .includes($("#lookup").value.toLowerCase()),
    );
    $("#records").innerHTML = raw(
      records.length + " records · open list",
      records,
    );
  };
  $("#lookup").oninput();
}
const oldRoutes = {
  bancada: "bench",
  projetos: "projects",
  experimentos: "experiments",
  analises: "analyses",
  caderno: "notebook",
};
async function route() {
  if (modal.open) modal.close();
  const token = ++version;
  let [page, id] = location.hash.slice(1).split("/");
  if (Object.hasOwn(oldRoutes, page)) {
    page = oldRoutes[page];
    window.history.replaceState(null, "", "#" + page + (id ? "/" + id : ""));
  }
  if (!Object.hasOwn(pages, page)) page = "bench";
  document.title = "Retina Lab · " + pages[page][0];
  $("nav").innerHTML = Object.entries(pages)
    .map(
      ([slug, [title, img]]) =>
        `<a href="#${slug}" ${slug === page ? 'aria-current="page" class="active"' : ""}>${icon(img)}${title}</a>`,
    )
    .join("");
  window.scrollTo(0, 0);
  if (page === "bench") return bench();
  if (page === "projects") return projects();
  if (page === "notebook") return notebook();
  if (page === "experiments" && !id) return experiments();
  main.innerHTML = "<p>Checking sources and results…</p>";
  if (page === "analyses") return analyses(keys.includes(id) ? id : "A", token);
  if (!/^[0-9a-f]{64}$/.test(id)) return experiments();
  return result(id, token);
}
async function action(type, id, b) {
  switch (type) {
    case "guide":
      return openDialog(
        "Lab guide",
        `<p>On the bench, select a research area to view the hypothesis or open the form. The illustrations are conceptual.</p>
    <p><b>Experiments</b> run synthetic scenarios in virtual time. Vary one parameter, keep the same seed and compare two runs.</p>
    <p><b>Analyses</b> recalculate results from published files. Blocked tests await further evidence.</p>
    <p><b>Notebook</b> collects protocols, sources and history. Open a result to replay it or download the package. Identical inputs reuse the same record.</p>
    <small>For computational research only. No scenario demonstrates therapeutic efficacy.</small>`,
      );
    case "close":
      return modal.close();
    case "device":
      return device(id);
    case "filter":
      filter = id;
      for (const el of document.querySelectorAll(".tabs button"))
        el.classList.toggle("active", el === b);
      return instruments();
    case "line":
      return openDialog(db.lines[id].title, evidence(id));
    case "design":
      return design(id || "A");
    case "analysis":
      if (location.hash === "#analyses/" + id) {
        await route();
        notify("Analysis recalculated with verified sources.");
      } else location.hash = "analyses/" + id;
      return;
    case "edit": {
      const p = db.history.find((h) => h.id === id).protocol;
      return design(p.model_id, p);
    }
    case "resume":
      queue.push(db.history.find((h) => h.id === id).protocol);
      return processQueue();
    case "replay":
      await api("/replay", { id });
      return notify("Identical replay · SHA-256 verified.");
    case "compare": {
      const data = await api("/compare", { a: id, b: $("#other").value });
      $("#diff").innerHTML =
        "<p>Difference in final contrasts in a.u. · second minus current</p>" +
        dl(
          Object.fromEntries(
            Object.entries(data.difference).map(([k, v]) => [names[k], fmt(v)]),
          ),
        ) +
        raw("What changed", data.changes);
    }
  }
}
document.addEventListener("click", async (e) => {
  if (e.target.closest("dialog a")) modal.close();
  const b = e.target.closest("button[data-action]");
  if (!b) return;
  b.disabled = true;
  try {
    await action(b.dataset.action, b.dataset.id, b);
  } catch (error) {
    fail(error);
  } finally {
    b.disabled = false;
  }
});
modal.addEventListener("click", (e) => {
  if (e.target === modal && !modal.matches(":hover")) modal.close();
});
window.onhashchange = () => route().catch(fail);
api()
  .then((data) => {
    db = data;
    return route();
  })
  .catch((e) => {
    $(".connect").textContent = "Engine unavailable";
    main.textContent = "Could not start the lab. " + e.message;
  });
