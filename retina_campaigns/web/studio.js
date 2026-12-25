import { createRetina } from "./matrix.js";
const $ = (q) => document.querySelector(q),
  main = $("main"),
  modal = $("dialog");
const esc = (x) =>
  String(x ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const icon = (k) =>
  `<svg class="ic" aria-hidden="true"><use href="/studio/ui.svg#${k}"/></svg>`;
const btn = (t, action, o = "", key = "", cls = "btn") =>
  `<button class="${cls}" data-action="${action}" data-key="${esc(key)}">${o ? icon(o) : ""}${t}</button>`;
const tool = (o, label, action) =>
  `<button class="icon" data-action="${action}" aria-label="${label}" title="${label}">${icon(o)}</button>`;
const go = (text, path, c = "link") =>
  `<a class="${c}" href="#${path}">${text} ${icon("arrow-right")}</a>`;
const displayStatus = (value) =>
  ({
    "EXPLORATÓRIO": "EXPLORATORY",
    "SINTÉTICO": "SYNTHETIC",
    "REANÁLISE": "REANALYSIS",
    BLOQUEADO: "BLOCKED",
    REFUTADO: "REFUTED",
    INCONCLUSIVO: "INCONCLUSIVE",
  })[value] ?? value;
const tag = (t, c = "") => `<span class="tag ${c}">${esc(displayStatus(t))}</span>`;
const displayKeys = {
  plano: "plan",
  identidade: "identity",
  controle: "control",
  cenario: "scenario",
  trocas: "substitutions",
};
const topicNames = {
  rna: "RNA",
  nad: "NAD",
  complemento: "complement",
  circuito: "circuit",
  metabolismo: "metabolism",
  envelhecimento: "aging",
  transplante: "transplantation",
  oncologia: "oncology",
  neuroprotecao: "neuroprotection",
  selecao: "selection",
  proteostase: "proteostasis",
  mitocondria: "mitochondria",
  "morte celular": "cell death",
  "glia muller": "Müller glia",
  "regeneracao animal": "animal regeneration",
  "terapia genica": "gene therapy",
};
const displayTopics = (topics) => {
  let text = String(topics ?? "");
  for (const [src, dst] of Object.entries(topicNames))
    text = text.replaceAll(src, dst);
  return text;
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
  return value;
};
const summary = (title, data) =>
  `<details><summary>${title}</summary><pre>${esc(JSON.stringify(present(data), null, 2))}</pre></details>`;
const fmt = (n, d = 4) =>
  n == null ? "—" : n.toLocaleString("en-US", { maximumFractionDigits: d });
const date = (t) =>
  new Date(t * 1000).toLocaleString("en-US", {
    dateStyle: "short",
    timeStyle: "short",
  });
const section = (t, right = "") =>
  `<div class="section"><h2>${t}</h2>${right}</div>`;
const top = (title, text, right = "") =>
  `<div class="top"><div><h1>${title}</h1><p>${text}</p></div>${right}</div>`;
const panel = (html) => `<section class="panel pad">${html}</section>`;
const bullet = (items) =>
  `<ul>${items.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`;
const newButton = (k) => btn("New campaign", "new", "plus", k || "B");
const opts = (entries, current) =>
  entries
    .map(
      ([id, title]) =>
        `<option value="${esc(id)}" ${String(id) === String(current) ? "selected" : ""}>${esc(title)}</option>`,
    )
    .join("");
const table = (head, rows) =>
  `<div class="scroll"><table><thead><tr>${head.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((t) => `<td>${esc(t)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
const nav = {
  researcher: ["Researcher", "layout-dashboard"],
  matrix: ["Matrix 3D", "box"],
  campaigns: ["Campaigns", "workflow"],
  findings: ["Findings", "lightbulb"],
  review: ["Review", "clipboard-check"],
  library: ["Library", "library-big"],
  instruments: ["Instruments", "microscope"],
};
const states = {
  scheduled: ["Scheduled", "gray"],
  running: ["Running", "blue"],
  queued: ["Queued", "ochre"],
  paused: ["Paused", "ochre"],
  done: ["Completed", ""],
  cancelled: ["Canceled", "gray"],
  blocked: ["Blocked", "ochre"],
  exhausted: ["Out of resources", "ochre"],
  failed: ["Failed", "red"],
};
const state = (s) => tag(...states[s]);
const human = {
  scheduled: "Scheduling",
  cycle: "Cycle",
  queued: "Queued",
  design: "Frozen design",
  measured: "Measurement",
  paused: "Pause",
  cancelled: "Cancellation",
  done: "Completion",
  blocked: "Blocked",
  failed: "Failed",
  exhausted: "Budget",
  approved: "Approval",
  technical: "Assessment",
  rejected: "Rejection",
};
const layerNames = {
  all: "All",
  rods: "Rods",
  cones: "Cones",
  glia: "Müller glia",
  neural: "Neural circuit",
  rpe: "RPE",
};
const tint = {
  all: "#d8e6f2",
  rods: "#59e4e3",
  cones: "#ffc07d",
  glia: "#8ee6b3",
  neural: "#b9b0ff",
  rpe: "#6bbaef",
};
const context = {
  all: "Schematic cross-section. Select a layer to see its role in the model.",
  rods: "Rhodopsin is associated with rods. The RHO reporter does not measure electrical activity in these cells.",
  cones:
    "The energy scenario represents an abstract compartment. Tissue ATP does not measure cone function.",
  glia: "Marker expression does not determine cell fate or integration.",
  neural:
    "Circuit shown for anatomical orientation. Electrical activity remains unvalidated.",
  rpe: "Retinal pigment epithelium. IDUA summarizes RNA from four healthy donors in two regions.",
};
const order = ["A", "B", "C", "D"],
  art = (k) => "/" + (k === "D" ? "retina" : k) + ".webp";
let cfg,
  list = [],
  gen = 0,
  page = "",
  item = "",
  view = null,
  layer = "all",
  timer,
  active,
  pausePoll = false;
const title = (k) =>
  ({
    A: "RHO trafficking and function",
    B: "Photoreceptor energy",
    C: "Glia and regeneration",
    D: "Multiscale integration",
  })[k] ?? cfg.missions[k].title;
const latest = () => list.find((c) => c.state === "done");
const brief = (c) =>
  `${title(c.plan.mission)} · ${cfg.policies[c.plan.policy]} · ${c.id.slice(0, 7)}`;
const live = (c) => c && ["queued", "running"].includes(c.state);
async function api(path, body) {
  const opts = body
    ? {
        method: "POST",
        headers: { "X-Retina-English": "1", "Content-Type": "application/json", "X-Retina": "2" },
        body: JSON.stringify(body),
      }
    : { headers: { "X-Retina-English": "1" } };
  const response = await fetch("/v2/" + path, opts),
    data = await response.json();
  if (!response.ok) throw new Error(data.error || "Communication failed");
  return data;
}
function toast(msg) {
  clearTimeout(timer);
  $("#alert").textContent = msg;
  timer = setTimeout(() => ($("#alert").textContent = ""), 4800);
}
function fail(e) {
  if (modal.open) $("#modalerror").textContent = e.message;
  else toast(e.message);
}
function dialog(t, html) {
  modal.innerHTML = `<div class="headRow"><h2 id="dialogTitle">${esc(t)}</h2>${tool("x", "Close", "close")}</div>${html}<p id="modalerror" class="error" role="alert"></p>`;
  if (!modal.open) modal.showModal();
}
async function refresh() {
  const d = await api("status");
  list = d.campaigns;
  $("#server").innerHTML =
    "<i></i>" + (d.online ? "Engine active" : "Engine idle");
  $("#server").className = d.online ? "online" : "";
}
function navigation() {
  $("nav").innerHTML = Object.entries(nav)
    .map(
      ([k, [label, i]], index) =>
        (index === 0
          ? '<div class="groupTitle">Lab</div>'
          : index === 5
            ? '<div class="groupTitle">Resources</div>'
            : "") +
        `<a href="#${k}" ${page === k ? 'class="selected" aria-current="page"' : ""}>${icon(i)}${label}${k === "campaigns" && list.length ? `<b>${list.length}</b>` : ""}</a>`,
    )
    .join("");
  $("#location").textContent = nav[page][0];
  document.title = nav[page][0] + " · Retina Lab";
}
function create(k = "B") {
  let p = cfg.missions[k].defaults;
  dialog(
    "New campaign",
    `<form id="mission">
 <label>Scientific mission<select id="key">${opts(
   order.map((k) => [k, k + " · " + title(k)]),
   k,
 )}</select></label>
 <div class="tip" id="aim">${esc(cfg.missions[k].question)}</div>
 <label>Experiment selection<select id="policy">${opts(Object.entries(cfg.policies), p.policy)}</select></label>
 <div class="two"><label>Simulation limit<input type="number" id="limit" min="1" max="100" value="${p.limit}" required></label>
 <label>Virtual replicates<input type="number" id="replicas" min="2" max="32" value="${p.replicas}" required></label></div>
 <details><summary>Seed and resource limits</summary><div class="two">
 ${[
   ["seed", "Seed", 0, 2147483647],
   ["cpu", "CPU (s)", 1, 3600],
   ["disk_mb", "Disk (MiB)", 1, 512],
   ["memory_mb", "Memory (MiB)", 128, 2048],
 ]
   .map(
     ([field, label, min, max]) =>
       `<label>${label}<input type="number" id="${field}" value="${p[field]}" min="${min}" max="${max}" required></label>`,
   )
   .join("")}</div></details>
 <details><summary>Continuous operation</summary><div class="two">
 <label>Campaigns in series<input type="number" id="cycles" min="1" max="30" value="1" required></label>
 <label>Interval in hours<input type="number" id="hours" min="0" max="168" value="0" disabled required></label>
 </div><p id="seriesInfo"></p></details>
 <p><small id="cover"></small></p>
 <p><small>The agent runs synthetic simulations, tests individual equations and compares published evidence. No candidate will be incorporated without review.</small></p>
 <button type="submit" class="btn">${icon("play")} Start campaign</button></form>`,
  );
  const cover = () => {
    $("#cover").textContent =
      "To test candidate models, plan at least " +
      { A: 3, B: 15, C: 3, D: 21 }[$("#key").value] +
      " simulations.";
  };
  function cost() {
    const n = +$("#cycles").value;
    $("#hours").disabled = n <= 1;
    $("#seriesInfo").textContent =
      n > 1
        ? `Up to ${n * +$("#limit").value} simulations and ${n * +$("#disk_mb").value} MiB. Each cycle starts after the previous cycle and the waiting interval, with the seed increased by 1. Keep the service running. The series stops if a cycle fails.`
        : "One campaign. Increase the number to schedule a series.";
  }
  $("#mission").oninput = cost;
  cover();
  cost();
  $("#key").onchange = (e) => {
    const m = cfg.missions[e.target.value];
    $("#aim").textContent = m.question;
    $("#limit").value = m.defaults.limit;
    cover();
    cost();
  };
  $("#mission").onsubmit = async (e) => {
    e.preventDefault();
    const submit = e.target.querySelector("[type=submit]");
    submit.disabled = true;
    const data = { mission: $("#key").value, policy: $("#policy").value };
    for (const name of [
      "seed",
      "replicas",
      "limit",
      "cpu",
      "disk_mb",
      "memory_mb",
    ])
      data[name] = +$("#" + name).value;
    const cycles = +$("#cycles").value;
    try {
      const d =
        cycles > 1
          ? await api("series", {
              plan: data,
              cycles,
              hours: +$("#hours").value,
            })
          : await api("campaigns", data);
      modal.close();
      location.hash = "campaigns/" + d.id;
    } catch (e) {
      fail(e);
    } finally {
      submit.disabled = false;
    }
  };
}
function row(c) {
  return `<a class="row" href="#campaigns/${c.id}"><img src="${art(c.plan.mission)}" alt=""><div><strong>${title(c.plan.mission)}</strong><small>${c.series ? "Cycle " + c.cycle + "/" + c.total + " · " : ""}${date(c.created)} · ${cfg.policies[c.plan.policy]} · ${c.count}/${c.plan.limit} simulations</small></div>${state(c.state)}${icon("chevron-right")}</a>`;
}
function rows(data) {
  return `<div class="panel">${data.map(row).join("") || '<div class="pad"><h3>No campaign history</h3><p>Choose a mission to start an autonomous investigation.</p></div>'}</div>`;
}
function scene(full = false) {
  return `<section class="scene ${full ? "full" : ""}"><div class="herohead"><div class="line"><h3>Retinal cross-section</h3><span class="badge">Matrix 3D</span></div><div class="line">${tool("rotate-ccw", "Reset camera", "reset")}${full ? "" : '<a class="icon" href="#matrix" aria-label="Explore Matrix 3D">' + icon("maximize-2") + "</a>"}</div></div>
 <div id="retina"></div>${full ? '<div id="liveRead" hidden></div>' : ""}
 <div class="legend">${Object.entries(layerNames)
   .map(
     ([id, name]) =>
       `<button data-action="layer" data-key="${id}"><i style="--color:${tint[id]}"></i>${name}</button>`,
   )
   .join("")}</div></section>`;
}
function setLayer(id) {
  layer = id;
  view.set({ layer });
  document.querySelectorAll('[data-action="layer"]').forEach((b) => {
    b.classList.toggle("active", b.dataset.key === id);
    b.setAttribute("aria-pressed", b.dataset.key === id);
  });
  if ($("#annotation")) $("#annotation").textContent = context[id];
}
function mount() {
  view = createRetina($("#retina"), setLayer);
  setLayer("all");
}
function plot(trial, key) {
  const groups = [
    ["cenario", "Scenario", "#008f81"],
    ["controle", "Control", "#6879bd"],
    ["rival", "Rival", "#c06725"],
  ].filter(([id]) => trial.analysis.series.some((r) => r.group === id));
  const all = trial.analysis.series.filter((r) => r.observable === key);
  if (!all.length) return "<p>No valid readings for this channel in the current model.</p>";
  const yMax = Math.min(
    1,
    Math.ceil((Math.max(...all.map((a) => a.high)) + 0.05) * 10) / 10,
  );
  const X = (t) => 37 + t * 60,
    Y = (v) => 143 - (127 * v) / yMax;
  return `<svg class="chart" viewBox="0 0 292 170" role="img" aria-label="Mean and empirical 95% range for ${cfg.names[key]}">
 ${[0, 1, 2, 3, 4]
   .map(
     (i) => `<path d="M37 ${Y((i * yMax) / 4)}H277" stroke="#dfe8ec"/>
 <g fill="#647985" font-size="10"><text x="29" text-anchor="end" y="${Y((i * yMax) / 4) + 3}">${fmt((i * yMax) / 4, 2)}</text>
 <text x="${X(i)}" y="161" text-anchor="middle">${i} τ</text></g>`,
   )
   .join("")}
 ${groups
   .map(([group, label, color]) => {
     const g = all.filter((r) => r.group === group);
     return g
       .map((r) => {
         const prev = g.find((p) => p.time === r.time - 1);
         return `<g fill="${color}">${
           !prev
             ? ""
             : `<polygon points="${X(prev.time)},${Y(prev.low)} ${X(prev.time)},${Y(prev.high)} ${X(r.time)},${Y(r.high)} ${X(r.time)},${Y(r.low)}" opacity=".20"/>
   <path d="M${X(prev.time)} ${Y(prev.mean)}L${X(r.time)} ${Y(r.mean)}" stroke="${color}" stroke-width="2.5" ${group === "controle" ? 'stroke-dasharray="5 3"' : ""}/>`
         }
   <circle cx="${X(r.time)}" cy="${Y(r.mean)}" r="3.4"><title>${label} · ${fmt(r.mean)} [${fmt(r.low)}, ${fmt(r.high)}]</title></circle></g>`;
       })
       .join("");
   })
   .join("")}</svg>
 <div class="legend">${groups.map(([, label, c]) => `<span><i style="--color:${c}"></i>${label}</span>`).join("")}</div>`;
}
const channel = (t) => ({ A: "trafego", B: "A", C: "marcador" })[t.design.key];
const exemplar = (d) =>
  d.trials.find((t) => t.design.mechanism === "M3" && t.design.strength > 0) ||
  d.trials.at(-1);
function snapshot(d) {
  if (!d?.count)
    return `<div class="panel pad reading"><span class="kicker">First investigation</span><h2>Photoreceptor energy</h2><p>Investigate how five energy models respond to changes in utilization capacity.</p><div class="tip">The agent generates hypotheses and tests equations on a synthetic holdout set.</div><div class="actions">${btn("Configure mission", "new", "settings-2", "B")}</div></div>`;
  const trial = exemplar(d),
    key = channel(trial),
    design = trial.design;
  return `<article class="panel pad reading"><div class="headRow"><div class="kicker">Latest campaign</div>${state(d.state)}</div>
 <div><h3>${cfg.names[key]} over time</h3><p>${design.mechanism === "linear" ? title(design.key) : "Model " + design.mechanism} · Increment ${fmt(design.strength)} · a.u.</p></div>
 <div>${plot(trial, key)}</div><small>F1 · Synthetic simulation · ${d.plan.replicas} replicates</small>
 <div class="actions">${go("View campaign", "campaigns/" + d.id, "btn white")}</div></article>`;
}
async function home(token) {
  const d = list.find((c) => live(c) && c.count) || latest();
  const data = d ? await api("campaigns/" + d.id) : null;
  if (token !== gen) return;
  main.innerHTML =
    top(
      "Autonomous researcher",
      "Monitor simulations and explore virtual retina results.",
      newButton(),
    ) +
    `<div class="split">${scene()}${snapshot(data)}</div>` +
    section("Research areas", go("All campaigns", "campaigns")) +
    `<div class="cards">${order
      .map((k) => {
        const n = list.filter(
          (c) => c.plan.mission === k && c.state === "done",
        ).length;
        return `<button data-action="mission" data-key="${k}" class="tile"><div class="art"><img src="${art(k)}" alt=""><b>Mission ${k}</b></div><div class="copy"><div class="headRow"><h3>${title(k)}</h3>${icon("arrow-up-right")}</div><small>${n ? n + " campaign" + (n === 1 ? " completed" : "s completed") : "Configure mission"}</small></div></button>`;
      })
      .join("")}</div>` +
    section("Recent activity", go("View findings", "findings")) +
    rows(list.slice(0, 4));
  mount();
}
function detail(k) {
  dialog(
    title(k),
    `<p>${cfg.missions[k].question}</p><div class="tip">${{ A: "Trafficking and signaling are independent by design. The Light assay remains blocked pending the Chen S02 table.", B: "M0 to M4 compare assumptions about carbon and redox state. Capacity varies on a synthetic scale.", C: "Two scenarios share a marker but differ in new cell production. The agent must recognize the ambiguity.", D: "The three families run separately. The agent checks which links the published data support." }[k]}</div>
 <div class="actions">${newButton(k)}${go("View evidence", "findings/" + k)}</div>`,
  );
}
const trialName = (t, i) =>
  `${i + 1} · ${t.design.key} · ${t.design.mechanism === "linear" ? "Linear" : t.design.mechanism} · Δ ${fmt(t.design.strength, 6)}`;
function readout(d, id, obs, time) {
  const t = d.trials[id];
  const points = t.analysis.series.filter(
    (r) => r.observable === obs && r.time === time,
  );
  const name = { cenario: "Scenario", controle: "Control", rival: "Rival" };
  return `<h3>${cfg.names[obs]} · τ = ${time}</h3>
 ${
   points.length
     ? table(
         ["Group", "Mean", "2.5%", "97.5%", "n"],
         points.map((r) => [
           name[r.group],
           fmt(r.mean),
           fmt(r.low),
           fmt(r.high),
           r.n,
         ]),
       )
     : "<p>No valid reading for this step. Check quality.</p>"
 }
 ${plot(t, obs)}
 <small>Arbitrary units · Empirical 95% range across virtual replicates.</small>
 ${summary("Simulation reading quality", t.qc)}`;
}
function selectors(d, side, init) {
  const ts = d.trials[init];
  return `<div class="controls"><label>Simulation ${side}<select id="sim${side}">${opts(
    d.trials.map((t, i) => [i, trialName(t, i)]),
    init,
  )}</select></label>
 <label>Channel<select id="obs${side}">${opts(
   Object.keys(ts.analysis.contrasts).map((k) => [k, cfg.names[k]]),
   channel(ts),
 )}</select></label></div>
 <div id="read${side}"></div>`;
}
function wire(d, side, render) {
  $("#sim" + side).onchange = (e) => {
    const t = d.trials[+e.target.value];
    $("#obs" + side).innerHTML = opts(
      Object.keys(t.analysis.contrasts).map((k) => [k, cfg.names[k]]),
      channel(t),
    );
    render();
  };
  $("#obs" + side).onchange = render;
}
async function matrix(uid, token) {
  const options = list.filter((c) => c.count);
  const current = options.find((c) => c.id === uid) || options[0];
  const d = current ? await api("campaigns/" + current.id) : null;
  if (token !== gen) return;
  const n = d ? d.trials.indexOf(exemplar(d)) : 0;
  let other = d?.trials.findIndex(
    (t, i) => i !== n && t.design.key === d.trials[n].design.key,
  );
  if (other < 0) other = n;
  main.innerHTML =
    top(
      "Matrix 3D",
      "Drag to rotate. Use the mouse wheel, pinch gesture or + and − keys to zoom.",
      newButton(),
    ) +
    scene(true) +
    panel(`<div class="controls"><label>Section depth<input id="cut" type="range" min="0" max="5" value="0"></label>
 <label><input id="regions" type="checkbox">RPE IDUA · CPM by region</label></div>
 <p id="annotation"></p><p id="region-note" hidden>Medians for four healthy donors with at least 20 nuclei per region. These are static data. The direction of the contrast changes when 50 nuclei are required.</p>`) +
    section("Compare scenarios", tag("F1 · Synthetic", "purple")) +
    (d
      ? `<div class="controls"><label>Campaign<select id="data">${opts(
          options.map((c) => [c.id, brief(c)]),
          d.id,
        )}</select></label><label>Virtual time · <span id="time-val">4</span> τ<input id="time" type="range" min="0" max="4" value="4"></label></div>
 <div class="two">${panel(selectors(d, "A", n))}${panel(selectors(d, "B", other))}</div>`
      : panel("Start a campaign to view synthetic trajectories.")) +
    `<div class="note">The anatomy is schematic. Readings are aggregated by group and do not assign values to individual cells. τ has no conversion to hours.</div>`;
  mount();
  $("#cut").oninput = (e) => view.set({ cut: e.target.value / 5 });
  $("#regions").onchange = (e) => {
    view.set({ values: e.target.checked ? cfg.regions : null });
    $("#region-note").hidden = !e.target.checked;
    if (e.target.checked) setLayer("rpe");
  };
  if (d) {
    $("#data").onchange = (e) => (location.hash = "matrix/" + e.target.value);
    function render() {
      const time = +$("#time").value;
      view.set({ time });
      $("#time-val").textContent = time;
      const measures = [];
      for (const side of ["A", "B"]) {
        const i = +$("#sim" + side).value,
          obs = $("#obs" + side).value;
        $("#read" + side).innerHTML = readout(d, i, obs, time);
        const m = d.trials[i].analysis.series.find(
          (r) =>
            r.observable === obs && r.group === "cenario" && r.time === time,
        );
        measures.push(`${side} · ${cfg.names[obs]} ${fmt(m?.mean)}`);
      }
      $("#liveRead").hidden = false;
      $("#liveRead").textContent =
        "τ = " +
        time +
        "   /   " +
        measures.join("   /   ") +
        "   ·   Synthetic means (a.u.)";
    }
    $("#time").oninput = render;
    for (const side of ["A", "B"]) wire(d, side, render);
    render();
  }
}
function queue() {
  main.innerHTML =
    top(
      "Campaigns",
      "The queue keeps running after the tab closes while the service is active.",
      newButton(),
    ) +
    rows(list) +
    section("Compare strategies") +
    panel(`<p>Compare strategies with the same mission, seed, number of simulations and resources. The metrics describe numerical exploration.</p>
 <div class="actions" style="margin-top:16px">${btn("Compare campaigns", "compare", "git-compare-arrows", "", "btn white")}${btn("Test three strategies", "benchmark", "workflow", "", "btn white")}</div>`);
}
function compareDialog() {
  const data = list
    .filter((c) => c.state === "done")
    .map((c) => [c.id, brief(c)]);
  if (data.length < 2) return toast("Complete at least two campaigns.");
  dialog(
    "Compare strategies",
    `<form id="compare">${[0, 1, 2].map((i) => `<label>Campaign ${i + 1}<select id="cmp${i}">${opts(i === 2 ? [["", "Optional"], ...data] : data, i < 2 ? data[i][0] : "")}</select></label>`).join("")}<button class="btn">Compare</button></form><div id="diff"></div>`,
  );
  $("#compare").onsubmit = async (e) => {
    e.preventDefault();
    const ids = [
      ...new Set([0, 1, 2].map((i) => $("#cmp" + i).value).filter(Boolean)),
    ];
    try {
      const data = await api("compare", { ids });
      $("#modalerror").textContent = "";
      $("#diff").innerHTML =
        table(
          [
            "Policy",
            "Designs",
            "Valid readings",
            "Challenges",
            "Separated",
            "Pairs",
            "Linear MAE",
          ],
          data.map((x) => [
            cfg.policies[x.policy],
            x.designs,
            x.usable,
            x.challenges,
            x.separated,
            x.matched,
            fmt(x.linear_mae, 6),
          ]),
        ) +
        "<p>MAE compares the linear family on the same holdouts with equal weight per mechanism. Challenges differ across designs. The count is descriptive and does not establish the superiority of the winning strategy.</p>";
    } catch (e) {
      fail(e);
    }
  };
}
function evidence(data) {
  return panel(`<div class="headRow"><h3>${esc(data.title)}</h3>${tag(data.fidelity + " · Reanalysis", "blue")}</div><p>${esc(data.summary)}</p>${bullet(data.findings)}
 ${table(
   ["Metric", "Value", "Unit"],
   data.metrics.map((m) => [m.label, fmt(m.value, 5), m.unit]),
 )}
 ${
   data.connections?.length
     ? table(
         ["Link", "Status", "Scope"],
         data.connections.map((c) => [c.link, displayStatus(c.status), c.scope]),
       )
     : ""
 }
 <div class="note"><strong>Evidence limits</strong>${bullet(data.limitations)}</div>${summary("Sources and integrity", { sources: data.sources, sha256: data.dataset_hashes })}`);
}
function proposals(d) {
  if (!d.report) return "";
  return (
    d.report.proposals
      .map((m, i) => {
        const reviews = d.reviews.filter((r) => r.proposal === m.proposal);
        const final = reviews.find((r) => r.stage !== "technical");
        return `<div class="panel pad"><div class="headRow"><strong>${m.line} · ${cfg.names[m.observable]} · ${m.mechanism}</strong>${tag(m.status, displayStatus(m.status) === "REFUTED" ? "red" : displayStatus(m.status) === "INCONCLUSIVE" ? "gray" : "blue")}</div>
  <p><code>${esc(m.formula)}</code></p><p>${esc(m.decision)}</p>
  <p><small>Candidate MAE ${fmt(m.mae, 6)} · Reference MAE ${fmt(m.baseline_mae, 6)} · Synthetic test</small></p>
  ${reviews.map((r) => `<p><strong>${human[r.stage]}</strong> · ${esc(r.actor)} · ${esc(r.note)}</p>`).join("")}
  ${summary("Equation, holdout and residuals", m)}
  ${final ? "" : `<div class="actions" style="margin-top:15px">${["EXPLORATORY", "EXPLORATÓRIO"].includes(m.status) ? (reviews.length ? btn("Approve as comparator", "approve", "check", i) : btn("How to review", "technical", "clipboard-check", i, "btn white")) : ""}${btn("Reject", "reject", "x", i, "btn danger")}</div>`}</div>`;
      })
      .join("") ||
    panel("The campaign did not reach enough levels to fit a candidate.")
  );
}
function selectCampaign(current, where) {
  const completed = list.filter((c) => c.state === "done");
  return `<div class="controls"><label>Campaign<select id="choose">${opts(
    completed.map((c) => [c.id, brief(c)]),
    current,
  )}</select></label>${go("View record", where + "/" + current)}</div>`;
}
async function review(uid, token) {
  const c = list.find((c) => c.id === uid && c.state === "done") || latest();
  const d = c ? await api("campaigns/" + c.id) : null;
  if (token !== gen) return;
  active = d;
  main.innerHTML =
    top(
      "Model review",
      "Candidate equations generated in an isolated process.",
    ) +
    (d
      ? selectCampaign(d.id, "campaigns") +
        `<div class="note">The equations approximate synthetic responses. Adoption as a comparator requires an independent technical assessment and a separate human decision.</div>` +
        proposals(d)
      : panel("Complete a campaign to review its candidates."));
  if (d)
    $("#choose").onchange = (e) =>
      (location.hash = "review/" + e.target.value);
}
function decide(action, i) {
  const m = active.report.proposals[i];
  if (action === "technical") {
    dialog(
      "Technical assessment",
      `<p>The independent reviewer must check the equation, data split and residuals. Record the assessment using the CLI in the authorized environment.</p><pre>python -m retina_campaigns review ${active.id} ${m.proposal} technical --actor "Reviewer name" --note "Reasoned assessment"</pre><p>After recording the assessment, reload the campaign. A different person may approve its use as a comparator.</p>`,
    );
    return;
  }
  const stage = action === "approve" ? "approved" : "rejected";
  dialog(
    human[stage],
    `<form id="decision"><p>${esc(m.formula)}</p><div class="tip">The decision is final for this record. Approval applies only to comparisons in future campaigns.</div>
  <label>Decision maker<input name="actor" required minlength="2" maxlength="120"></label>
  <label>Rationale<textarea name="note" required minlength="2" maxlength="800"></textarea></label>
  <button class="btn">Record decision</button></form>`,
  );
  $("#decision").onsubmit = async (e) => {
    e.preventDefault();
    try {
      await api("campaigns/" + active.id + "/review", {
        proposal: m.proposal,
        stage,
        ...Object.fromEntries(new FormData(e.target)),
      });
      modal.close();
      await route(false);
    } catch (e) {
      fail(e);
    }
  };
}
async function campaign(id, token) {
  const d = await api("campaigns/" + id);
  if (token !== gen) return;
  active = d;
  const p = d.plan,
    r = d.report;
  let tools = [];
  if (live(d)) tools.push(btn("Pause", "pause", "pause", id));
  if (d.state === "paused") tools.push(btn("Resume", "resume", "play", id));
  if (live(d) || d.state === "paused")
    tools.push(btn("Cancel", "cancel", "square", id, "btn danger"));
  if (
    d.cadence &&
    list.some(
      (c) =>
        c.series === d.cadence.series &&
        ["running", "scheduled", "paused", "queued"].includes(c.state),
    )
  )
    tools.push(
      btn(
        "Cancel series",
        "cancel-series",
        "square",
        d.cadence.series,
        "btn danger",
      ),
    );
  if (r)
    tools.push(
      btn("Replay", "replay", "rotate-ccw", id, "btn white"),
      `<a class="btn" download="campaign-${id.slice(0, 8)}.zip" href="/v2/export/${id}.zip">${icon("download")} Export ZIP</a>`,
    );
  const trialRows = d.trials
    .map(
      (t, i) =>
        `<button class="row" data-action="trial" data-key="${i}"><div><strong>${trialName(t, i)}</strong><small>${esc(t.analysis.decision)} · ${t.n} readings</small></div>${icon("chevron-right")}</button>`,
    )
    .join("");
  main.innerHTML =
    top(
      title(p.mission),
      cfg.missions[p.mission].question,
      `<div class="actions">${tools.join("")}</div>`,
    ) +
    panel(`<div class="headRow"><div class="line">${state(d.state)}<strong>${d.count} of ${p.limit} simulations</strong></div><code>${d.id.slice(0, 12)}</code></div>
 ${d.cadence ? `<p>Series ${d.cadence.series.slice(0, 7)} · Cycle ${d.cadence.cycle} of ${d.cadence.total} · Interval of ${d.cadence.hours} h after each campaign ends.</p>` : ""}
 <div class="progress"><i style="width:${(100 * d.count) / p.limit}%"></i></div>
 <small>${cfg.policies[p.policy]} · Seed ${p.seed} · ${p.replicas} replicates · CPU ${fmt(d.cpu, 2)} / ${p.cpu} s · ${fmt(d.bytes / 1048576, 2)} / ${p.disk_mb} MiB</small>
 <p>${esc(d.reason || d.planned?.reason || "Waiting for worker.")}</p>${r && d.parent ? "<p>Replay identical to the original report.</p>" : ""}`) +
    (r
      ? section("Agent conclusions", tag("F1 · Synthetic", "purple")) +
        panel(
          `${bullet(r.synthetic)}<div class="tip">${esc(r.caution)}</div><div class="actions">${go("Explore in Matrix", "matrix/" + id, "btn white")}${go("Review " + r.proposals.length + " candidates", "review/" + id)}</div>${summary("Sensitivity and comparators", { sensitivity: r.sensitivity, comparators: r.prior_comparison })}`,
        ) +
        section("Next investigations") +
        panel(bullet(r.next)) +
        (r.reading
          ? section(
              "Suggested reading",
              go("Open library", "library"),
            ) +
            '<div class="note">Automatic search for “' +
            esc(r.reading.query) +
            "”. The lab has not yet reviewed these articles.</div>" +
            papers(r.reading.papers)
          : "")
      : "") +
    section("Simulations and decisions") +
    `<div class="panel">${trialRows || '<p class="pad">No completed measurements.</p>'}</div>` +
    (r
      ? section("Comparison with published data") + evidence(r.evidence)
      : "") +
    section("Campaign notebook") +
    panel(`<p>Plan <code>${d.seal}</code></p><p>Result <code>${d.checksum || "Pending"}</code></p>${summary("Protocol, models and environment", { plan: d.plan, identity: d.identity, comparators: d.approved })}
 <details><summary>History and rationale</summary>${d.events.map((v) => `<p><small>${date(v.at)} · ${human[v.action] || v.action}</small><br>${esc(v.note)}</p>`).join("")}</details>`);
}
function trial(i) {
  const t = active.trials[i],
    h = t.design.challenge;
  dialog(
    trialName(t, +i),
    `<p>${esc(t.design.reason)}</p><div class="tip">${esc(t.analysis.decision)} Synthetic simulation.</div>
 ${
   h
     ? `<h3>Frozen prediction</h3><p>${esc(h.question)}</p>
 <p>Constant ${fmt(h.constant)} · Interpolated ${fmt(h.linear)} · Reading ${fmt(t.test.value)}</p>
 <p><strong>${esc(t.test.decision)}</strong> · Gain ${fmt(t.test.gain)} a.u.</p><small>${esc(h.rule)}</small>`
     : ""
 }
 ${readout(active, i, channel(t), 4)}${summary("Means, intervals and identity", t)}`,
  );
}
async function discoveries(k, token) {
  if (!order.includes(k)) k = "B";
  const last = list.find((c) => c.state === "done" && c.plan.mission === k);
  const [data, d] = await Promise.all([
    api("evidence/" + k),
    last ? api("campaigns/" + last.id) : null,
  ]);
  if (token !== gen) return;
  main.innerHTML =
    top(
      "Findings",
      "See also refuted hypotheses, negative results and measurement limitations.",
      newButton(k),
    ) +
    '<div class="segment">' +
    order
      .map((id) =>
        btn("Mission " + id, "evidence", "", id, k === id ? "active" : ""),
      )
      .join("") +
    "</div>" +
    section(title(k)) +
    evidence(data) +
    (d
      ? section("Latest campaign", go("View report", "campaigns/" + d.id)) +
        panel(
          tag("F1 · Synthetic simulation", "purple") +
            bullet(d.report.synthetic) +
            (d.report.proposals.length
              ? "<p>" +
                Object.entries(d.report.candidate_counts)
                  .map(([k, v]) =>
                    tag(displayStatus(k) + " · " + v, displayStatus(k) === "REFUTED" ? "red" : "gray"),
                  )
                  .join(" ") +
                "</p>"
              : "") +
            '<div class="tip">' +
            esc(d.report.caution) +
            "</div>" +
            go("View equations and residuals", "review/" + d.id),
        )
      : "") +
    '<div class="note">F1 records simulations. F2 identifies reanalyses of published observations. Agreement with the simulator itself does not validate a prediction in patients.</div>';
}
function papers(matches) {
  return (
    matches
      .map(
        (
          m,
        ) => `<article class="article"><a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer"><strong>${esc(m.title)}</strong> ${icon("external-link")}</a>
 <p>${esc(m.author)} · ${esc(m.journal)} · ${m.year}</p><small>PMID ${esc(m.pmid)} ${m.preprint ? " · Preprint" : ""} · ${esc(displayTopics(m.topics))}</small></article>`,
      )
      .join("") || panel("No titles found. Try fewer terms.")
  );
}
function library(token) {
  main.innerHTML =
    top(
      "Library",
      "Search the local library by title, author, topic or PMID.",
    ) +
    `<form id="search"><div class="controls"><label>Search terms<input id="query" placeholder="e.g., rhodopsin, energy, cones" maxlength="120" type="search"></label>
 <button class="btn">${icon("search")} Search</button></div></form>
 <div class="note">Up to 30 records per search. PubMed access requires an internet connection. References are suggested reading and do not automatically become part of the evidence used by the engine.</div><div id="results"></div>`;
  let searchId = 0;
  async function search(e) {
    e?.preventDefault();
    const mine = ++searchId;
    $("#results").textContent = "Searching the library…";
    try {
      const matches = await api(
        "library?q=" + encodeURIComponent($("#query").value),
      );
      if (token === gen && mine === searchId)
        $("#results").innerHTML = papers(matches);
    } catch (e) {
      if (token === gen) $("#results").textContent = e.message;
    }
  }
  $("#search").onsubmit = search;
  search();
}
function instruments() {
  const blocks = [true, false].map((enabled) => {
    const rows = cfg.instruments
      .map((x, i) =>
        x.operational === enabled
          ? `<button class="row" data-action="instrument" data-key="${i}"><div><strong>${esc(x.name)}</strong><small>${esc(x.station)}</small></div>${tag(x.status, enabled ? "blue" : "gray")}${icon("chevron-right")}</button>`
          : "",
      )
      .join("");
    return (
      section(enabled ? "Available" : "Awaiting data or validation") +
      '<div class="panel">' +
      rows +
      "</div>"
    );
  });
  main.innerHTML =
    top(
      "Instruments",
      "Open an instrument card to check what it measures and where its limits apply.",
      btn("RHO controls", "audit", "activity", "", "btn white"),
    ) + blocks.join("");
}
function guide() {
  dialog(
    "Lab guide",
    `<h3>1. Choose a mission</h3><p>Start with energy to compare five models. The adaptive strategy selects new assays based on earlier readings. The simulation limit applies to each campaign.</p>
 <h3>2. Follow the decisions</h3><p>Open the campaign to view each assay design, prediction and measurements. The service can continue after the tab closes. You can pause and resume from the same screen.</p>
 <h3>3. Compare readings</h3><p>In Matrix 3D, rotate the cross-section and adjust virtual time. The curve shows the mean across replicates. The shaded band represents the spread of readings.</p>
 <h3>4. Review limitations</h3><p>Open Findings for external evidence and Review to inspect the proposed equations. Use Export ZIP to reproduce the campaign. Computational conclusions do not guide treatment.</p>
 <div class="actions">${go("View campaigns", "campaigns")}${go("Open Matrix", "matrix")}</div>`,
  );
}
function benchmark() {
  dialog(
    "Test three strategies",
    `<form id="benchmark"><label>Mission<select id="benchkey">${opts(
      order.map((k) => [k, k + " · " + title(k)]),
      "B",
    )}</select></label>
 <p>The agent runs three campaigns with identical initial parameters. Experiments follow adaptive, fixed-grid and random selection strategies.</p><div class="tip" id="cost"></div>
 <button class="btn">Start three campaigns</button></form>`,
  );
  function cost() {
    const p = cfg.missions[$("#benchkey").value].defaults;
    $("#cost").textContent =
      `Up to ${p.limit * 3} simulations · ${p.replicas} replicates · Seed ${p.seed} · Up to ${3 * p.disk_mb} MiB.`;
  }
  $("#benchkey").onchange = cost;
  cost();
  $("#benchmark").onsubmit = async (e) => {
    e.preventDefault();
    const button = e.target.querySelector("button");
    button.disabled = true;
    const mission = $("#benchkey").value;
    let n = 0;
    try {
      for (const policy of ["random", "fixed", "adaptive"]) {
        await api("campaigns", { mission, policy });
        n++;
      }
      modal.close();
      await route(false);
      toast("Three campaigns queued. Compare the results once all three finish.");
    } catch (e) {
      modal.close();
      await route(false);
      toast(n + " of 3 campaigns created. " + e.message);
    }
  };
}
async function action(b) {
  const { action: a, key: k } = b.dataset;
  switch (a) {
    case "close":
      return modal.close();
    case "menu":
      return document.body.classList.toggle("show-menu");
    case "guide":
      return guide();
    case "new":
      return create(k);
    case "mission":
      return detail(k);
    case "layer":
      return setLayer(k);
    case "reset":
      return view.reset();
    case "evidence":
      return (location.hash = "findings/" + k);
    case "trial":
      return trial(k);
    case "benchmark":
      return benchmark();
    case "compare":
      return compareDialog();
    case "technical":
    case "approve":
    case "reject":
      return decide(a, k);
    case "instrument": {
      const x = cfg.instruments[+k];
      return dialog(
        x.name,
        `<div class="headRow">${tag(x.status)}${esc(x.station)}</div><p>${esc(x.source)}</p>
   ${
     x.operational
       ? table(
           ["Quantity", "Specification"],
           [
             ["Reading", cfg.names[x.observable] || x.observable],
             ["Unit", x.unit],
             ["Resolution", fmt(x.resolution)],
             ["Range", x.dynamic_range?.join(" – ") || "—"],
             ["Limit of detection", fmt(x.lod)],
             ["Uncertainty", fmt(x.uncertainty)],
             ["Capacity", fmt(x.capacity)],
           ],
         )
       : ""
   }
   ${summary("Instrument contract", x)}`,
      );
    }
    case "audit": {
      const token = gen,
        data = await api("instruments/rho");
      if (token === gen) dialog("RHO controls", evidence(data));
      return;
    }
    case "cancel-series": {
      if (
        !confirm("Cancel all unfinished cycles in this series?")
      )
        return;
      const result = await api("series/" + k + "/cancel", {});
      await route(false);
      toast(result.cancelled + " cycles canceled.");
      return;
    }
    case "pause":
    case "resume":
    case "cancel":
    case "replay": {
      if (
        a === "cancel" &&
        !confirm(
          "Cancel permanently? Completed measurements will remain in the history." +
            (active?.cadence
              ? " Subsequent cycles in this series will be blocked."
              : ""),
        )
      )
        return;
      pausePoll = true;
      b.disabled = true;
      try {
        const d = await api("campaigns/" + k + "/" + a, {});
        if (a === "replay") location.hash = "campaigns/" + d.id;
        else await route(false);
      } finally {
        pausePoll = false;
        b.disabled = false;
      }
    }
  }
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-action]");
  if (b) {
    action(b).catch(fail);
    return;
  }
  if (e.target.closest("a") || e.target.id === "shade") {
    document.body.classList.remove("show-menu");
    if (modal.open && e.target.closest('a[href^="#"]')) modal.close();
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") document.body.classList.remove("show-menu");
});
const oldRoutes = {
  pesquisador: "researcher",
  campanhas: "campaigns",
  descobertas: "findings",
  revisao: "review",
  biblioteca: "library",
  instrumentos: "instruments",
};
async function route(reset = true) {
  const token = ++gen;
  view?.dispose();
  view = null;
  active = null;
  if (reset) {
    modal.close();
    window.scrollTo(0, 0);
  }
  [page, item = ""] = location.hash.slice(1).split("/");
  if (Object.hasOwn(oldRoutes, page)) {
    page = oldRoutes[page];
    window.history.replaceState(null, "", "#" + page + (item ? "/" + item : ""));
  }
  if (!Object.hasOwn(nav, page)) page = "researcher";
  if (!/^(?:[a-f0-9]{32}|[ABCD])$/.test(item)) item = "";
  try {
    if (!cfg) {
      cfg = await api("config");
      Object.assign(cfg.names, {
        N: "NAD+ fraction",
        trafego: "Trafficking",
        sinal: "Signaling",
        abundancia: "Abundance",
        marcador: "Marker",
        sobrevivencia: "Survival",
      });
      Object.assign(cfg.policies, {
        adaptive: "Adaptive",
        fixed: "Fixed grid",
        random: "Random",
      });
    }
    await refresh();
    if (gen !== token) return;
    navigation();
    switch (page) {
      case "researcher":
        return await home(token);
      case "matrix":
        return await matrix(item, token);
      case "campaigns":
        return item ? await campaign(item, token) : queue();
      case "findings":
        return await discoveries(item, token);
      case "review":
        return await review(item, token);
      case "library":
        return library(token);
      case "instruments":
        return instruments();
    }
  } catch (e) {
    if (token === gen)
      main.innerHTML = panel(
        `<h3>Could not open this page</h3><p>${esc(e.message)}</p>${go("Back to home", "researcher")}`,
      );
  }
}
window.addEventListener("hashchange", () => route());
async function poll() {
  const token = gen;
  try {
    if (cfg && !document.hidden && !pausePoll && !modal.open) {
      const before = list;
      await refresh();
      if (token === gen && !pausePoll && !modal.open) {
        if (before.length !== list.length) navigation();
        if (page === "campaigns") {
          if (!item && JSON.stringify(before) !== JSON.stringify(list)) queue();
          const now = list.find((c) => c.id === item);
          if (
            active &&
            now &&
            (now.state !== active.state || now.count !== active.count) &&
            !$("main details[open]")
          )
            await campaign(item, token);
        } else if (
          page === "researcher" &&
          before.find((c) => c.state === "done")?.id !== latest()?.id
        )
          await route(false);
      }
    }
  } catch (e) {
    $("#server").textContent = "Offline";
    $("#server").className = "";
  } finally {
    setTimeout(poll, list.some(live) ? 900 : 5000);
  }
}
route().then(() => setTimeout(poll, 1200));
