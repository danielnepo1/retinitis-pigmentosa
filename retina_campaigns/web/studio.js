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
const tag = (t, c = "") => `<span class="tag ${c}">${esc(t)}</span>`;
const summary = (title, data) =>
  `<details><summary>${title}</summary><pre>${esc(JSON.stringify(data, null, 2))}</pre></details>`;
const fmt = (n, d = 4) =>
  n == null ? "—" : n.toLocaleString("pt-BR", { maximumFractionDigits: d });
const date = (t) =>
  new Date(t * 1000).toLocaleString("pt-BR", {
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
const newButton = (k) => btn("Nova campanha", "new", "plus", k || "B");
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
  pesquisador: ["Pesquisador", "layout-dashboard"],
  matrix: ["Matrix 3D", "box"],
  campanhas: ["Campanhas", "workflow"],
  descobertas: ["Descobertas", "lightbulb"],
  revisao: ["Revisão", "clipboard-check"],
  biblioteca: ["Biblioteca", "library-big"],
  instrumentos: ["Instrumentos", "microscope"],
};
const states = {
  scheduled: ["Agendada", "gray"],
  running: ["Executando", "blue"],
  queued: ["Na fila", "ochre"],
  paused: ["Pausada", "ochre"],
  done: ["Concluída", ""],
  cancelled: ["Cancelada", "gray"],
  blocked: ["Bloqueada", "ochre"],
  exhausted: ["Sem recursos", "ochre"],
  failed: ["Falha", "red"],
};
const state = (s) => tag(...states[s]);
const human = {
  scheduled: "Agendamento",
  cycle: "Ciclo",
  queued: "Na fila",
  design: "Desenho congelado",
  measured: "Medição",
  paused: "Pausa",
  cancelled: "Cancelamento",
  done: "Conclusão",
  blocked: "Bloqueio",
  failed: "Falha",
  exhausted: "Orçamento",
  approved: "Aprovação",
  technical: "Parecer",
  rejected: "Rejeição",
};
const layerNames = {
  all: "Todas",
  rods: "Bastonetes",
  cones: "Cones",
  glia: "Glia de Müller",
  neural: "Circuito neural",
  rpe: "EPR",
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
  all: "Anatomia esquemática em corte. Selecione uma camada para consultar seu papel no modelo.",
  rods: "A rodopsina está associada aos bastonetes. O repórter de RHO não é uma medição elétrica dessas células.",
  cones:
    "O cenário energético representa um compartimento abstrato. ATP tecidual não mede a função de um cone.",
  glia: "A expressão de um marcador não determina o destino da célula nem sua integração.",
  neural:
    "Circuito representado para orientação anatômica. A atividade elétrica permanece sem validação.",
  rpe: "Epitélio pigmentar da retina. IDUA resume RNA de quatro doadores saudáveis em duas regiões.",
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
const title = (k) => cfg.missions[k].title;
const latest = () => list.find((c) => c.state === "done");
const brief = (c) =>
  `${title(c.plan.mission)} · ${cfg.policies[c.plan.policy]} · ${c.id.slice(0, 7)}`;
const live = (c) => c && ["queued", "running"].includes(c.state);
async function api(path, body) {
  const opts = body
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Retina": "2" },
        body: JSON.stringify(body),
      }
    : {};
  const response = await fetch("/v2/" + path, opts),
    data = await response.json();
  if (!response.ok) throw new Error(data.error || "Falha de comunicação");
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
  modal.innerHTML = `<div class="headRow"><h2 id="dialogTitle">${esc(t)}</h2>${tool("x", "Fechar", "close")}</div>${html}<p id="modalerror" class="error" role="alert"></p>`;
  if (!modal.open) modal.showModal();
}
async function refresh() {
  const d = await api("status");
  list = d.campaigns;
  $("#server").innerHTML =
    "<i></i>" + (d.online ? "Motor ativo" : "Motor em espera");
  $("#server").className = d.online ? "online" : "";
}
function navigation() {
  $("nav").innerHTML = Object.entries(nav)
    .map(
      ([k, [label, i]], index) =>
        (index === 0
          ? '<div class="groupTitle">Laboratório</div>'
          : index === 5
            ? '<div class="groupTitle">Recursos</div>'
            : "") +
        `<a href="#${k}" ${page === k ? 'class="selected" aria-current="page"' : ""}>${icon(i)}${label}${k === "campanhas" && list.length ? `<b>${list.length}</b>` : ""}</a>`,
    )
    .join("");
  $("#location").textContent = nav[page][0];
  document.title = nav[page][0] + " · Retina Lab";
}
function create(k = "B") {
  let p = cfg.missions[k].defaults;
  dialog(
    "Nova campanha",
    `<form id="mission">
 <label>Missão científica<select id="key">${opts(
   order.map((k) => [k, k + " · " + title(k)]),
   k,
 )}</select></label>
 <div class="tip" id="aim">${esc(cfg.missions[k].question)}</div>
 <label>Seleção de experimentos<select id="policy">${opts(Object.entries(cfg.policies), p.policy)}</select></label>
 <div class="two"><label>Limite de simulações<input type="number" id="limit" min="1" max="100" value="${p.limit}" required></label>
 <label>Réplicas virtuais<input type="number" id="replicas" min="2" max="32" value="${p.replicas}" required></label></div>
 <details><summary>Semente e limites de recursos</summary><div class="two">
 ${[
   ["seed", "Semente", 0, 2147483647],
   ["cpu", "CPU (s)", 1, 3600],
   ["disk_mb", "Disco (MiB)", 1, 512],
   ["memory_mb", "Memória (MiB)", 128, 2048],
 ]
   .map(
     ([field, label, min, max]) =>
       `<label>${label}<input type="number" id="${field}" value="${p[field]}" min="${min}" max="${max}" required></label>`,
   )
   .join("")}</div></details>
 <details><summary>Execução contínua</summary><div class="two">
 <label>Campanhas na série<input type="number" id="cycles" min="1" max="30" value="1" required></label>
 <label>Intervalo em horas<input type="number" id="hours" min="0" max="168" value="0" disabled required></label>
 </div><p id="seriesInfo"></p></details>
 <p><small id="cover"></small></p>
 <p><small>O agente executará simulações sintéticas, testará equações isoladas e comparará evidências publicadas. Nenhum candidato será incorporado sem revisão.</small></p>
 <button type="submit" class="btn">${icon("play")} Iniciar campanha</button></form>`,
  );
  const cover = () => {
    $("#cover").textContent =
      "Para testar modelos candidatos, planeje pelo menos " +
      { A: 3, B: 15, C: 3, D: 21 }[$("#key").value] +
      " simulações.";
  };
  function cost() {
    const n = +$("#cycles").value;
    $("#hours").disabled = n <= 1;
    $("#seriesInfo").textContent =
      n > 1
        ? `Até ${n * +$("#limit").value} simulações e ${n * +$("#disk_mb").value} MiB. Cada ciclo começa após o anterior e o intervalo, com a semente acrescida de 1. O serviço precisa permanecer ativo. A série para se um ciclo falhar.`
        : "Uma campanha. Aumente a quantidade para programar uma série.";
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
      location.hash = "campanhas/" + d.id;
    } catch (e) {
      fail(e);
    } finally {
      submit.disabled = false;
    }
  };
}
function row(c) {
  return `<a class="row" href="#campanhas/${c.id}"><img src="${art(c.plan.mission)}" alt=""><div><strong>${title(c.plan.mission)}</strong><small>${c.series ? "Ciclo " + c.cycle + "/" + c.total + " · " : ""}${date(c.created)} · ${cfg.policies[c.plan.policy]} · ${c.count}/${c.plan.limit} simulações</small></div>${state(c.state)}${icon("chevron-right")}</a>`;
}
function rows(data) {
  return `<div class="panel">${data.map(row).join("") || '<div class="pad"><h3>Sem campanhas no histórico</h3><p>Escolha uma missão para iniciar uma investigação autônoma.</p></div>'}</div>`;
}
function scene(full = false) {
  return `<section class="scene ${full ? "full" : ""}"><div class="herohead"><div class="line"><h3>Retina em corte</h3><span class="badge">Matrix 3D</span></div><div class="line">${tool("rotate-ccw", "Restaurar câmera", "reset")}${full ? "" : '<a class="icon" href="#matrix" aria-label="Explorar Matrix 3D">' + icon("maximize-2") + "</a>"}</div></div>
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
    ["cenario", "Cenário", "#008f81"],
    ["controle", "Controle", "#6879bd"],
    ["rival", "Rival", "#c06725"],
  ].filter(([id]) => trial.analysis.series.some((r) => r.group === id));
  const all = trial.analysis.series.filter((r) => r.observable === key);
  if (!all.length) return "<p>Canal sem leituras válidas neste modelo.</p>";
  const yMax = Math.min(
    1,
    Math.ceil((Math.max(...all.map((a) => a.high)) + 0.05) * 10) / 10,
  );
  const X = (t) => 37 + t * 60,
    Y = (v) => 143 - (127 * v) / yMax;
  return `<svg class="chart" viewBox="0 0 292 170" role="img" aria-label="Média e faixa empírica de 95% de ${cfg.names[key]}">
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
    return `<div class="panel pad reading"><span class="kicker">Primeira investigação</span><h2>Energia dos fotorreceptores</h2><p>Investigue como cinco modelos de energia respondem quando a capacidade de utilização varia.</p><div class="tip">O agente cria hipóteses e testa equações com uma reserva sintética para avaliação.</div><div class="actions">${btn("Configurar missão", "new", "settings-2", "B")}</div></div>`;
  const trial = exemplar(d),
    key = channel(trial),
    design = trial.design;
  return `<article class="panel pad reading"><div class="headRow"><div class="kicker">Última campanha</div>${state(d.state)}</div>
 <div><h3>${cfg.names[key]} ao longo do tempo</h3><p>${design.mechanism === "linear" ? title(design.key) : "Modelo " + design.mechanism} · Incremento ${fmt(design.strength)} · u.a.</p></div>
 <div>${plot(trial, key)}</div><small>F1 · Simulação sintética · ${d.plan.replicas} réplicas</small>
 <div class="actions">${go("Ver campanha", "campanhas/" + d.id, "btn white")}</div></article>`;
}
async function home(token) {
  const d = list.find((c) => live(c) && c.count) || latest();
  const data = d ? await api("campaigns/" + d.id) : null;
  if (token !== gen) return;
  main.innerHTML =
    top(
      "Pesquisador autônomo",
      "Acompanhe as simulações e explore os resultados da retina virtual.",
      newButton(),
    ) +
    `<div class="split">${scene()}${snapshot(data)}</div>` +
    section("Linhas de pesquisa", go("Todas as campanhas", "campanhas")) +
    `<div class="cards">${order
      .map((k) => {
        const n = list.filter(
          (c) => c.plan.mission === k && c.state === "done",
        ).length;
        return `<button data-action="mission" data-key="${k}" class="tile"><div class="art"><img src="${art(k)}" alt=""><b>Missão ${k}</b></div><div class="copy"><div class="headRow"><h3>${title(k)}</h3>${icon("arrow-up-right")}</div><small>${n ? n + " campanha" + (n === 1 ? " concluída" : "s concluídas") : "Configurar missão"}</small></div></button>`;
      })
      .join("")}</div>` +
    section("Atividade recente", go("Ver descobertas", "descobertas")) +
    rows(list.slice(0, 4));
  mount();
}
function detail(k) {
  dialog(
    title(k),
    `<p>${cfg.missions[k].question}</p><div class="tip">${{ A: "Tráfego e sinal são independentes por construção. O ensaio Light permanece bloqueado até obter a tabela S02 de Chen.", B: "M0 a M4 comparam premissas sobre carbono e estado redox. A capacidade varia em escala sintética.", C: "Dois cenários compartilham o marcador e diferem na geração de novas células. O agente deve reconhecer a ambiguidade.", D: "As três famílias são executadas em separado. O agente verifica os vínculos que têm suporte nos dados publicados." }[k]}</div>
 <div class="actions">${newButton(k)}${go("Consultar evidência", "descobertas/" + k)}</div>`,
  );
}
const trialName = (t, i) =>
  `${i + 1} · ${t.design.key} · ${t.design.mechanism === "linear" ? "Linear" : t.design.mechanism} · Δ ${fmt(t.design.strength, 6)}`;
function readout(d, id, obs, time) {
  const t = d.trials[id];
  const points = t.analysis.series.filter(
    (r) => r.observable === obs && r.time === time,
  );
  const name = { cenario: "Cenário", controle: "Controle", rival: "Rival" };
  return `<h3>${cfg.names[obs]} · τ = ${time}</h3>
 ${
   points.length
     ? table(
         ["Grupo", "Média", "2,5%", "97,5%", "n"],
         points.map((r) => [
           name[r.group],
           fmt(r.mean),
           fmt(r.low),
           fmt(r.high),
           r.n,
         ]),
       )
     : "<p>Sem leitura válida nesta etapa. Consulte a qualidade.</p>"
 }
 ${plot(t, obs)}
 <small>Unidades arbitrárias · Faixa empírica de 95% entre réplicas virtuais.</small>
 ${summary("Qualidade das leituras da simulação", t.qc)}`;
}
function selectors(d, side, init) {
  const ts = d.trials[init];
  return `<div class="controls"><label>Simulação ${side}<select id="sim${side}">${opts(
    d.trials.map((t, i) => [i, trialName(t, i)]),
    init,
  )}</select></label>
 <label>Canal<select id="obs${side}">${opts(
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
      "Arraste para girar. Use a roda, a pinça ou as teclas + e − para ampliar.",
      newButton(),
    ) +
    scene(true) +
    panel(`<div class="controls"><label>Profundidade de corte<input id="cut" type="range" min="0" max="5" value="0"></label>
 <label><input id="regions" type="checkbox">IDUA no EPR · CPM por região</label></div>
 <p id="annotation"></p><p id="region-note" hidden>Medianas de quatro doadores saudáveis com pelo menos 20 núcleos por região. São dados estáticos. A direção do contraste muda ao exigir 50 núcleos.</p>`) +
    section("Comparar cenários", tag("F1 · Sintético", "purple")) +
    (d
      ? `<div class="controls"><label>Campanha<select id="data">${opts(
          options.map((c) => [c.id, brief(c)]),
          d.id,
        )}</select></label><label>Tempo virtual · <span id="time-val">4</span> τ<input id="time" type="range" min="0" max="4" value="4"></label></div>
 <div class="two">${panel(selectors(d, "A", n))}${panel(selectors(d, "B", other))}</div>`
      : panel("Inicie uma campanha para observar as trajetórias sintéticas.")) +
    `<div class="note">A anatomia é esquemática. As leituras são agregadas por grupo e não atribuem valores a células individuais. τ não tem conversão para horas.</div>`;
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
        "   ·   Médias sintéticas (u.a.)";
    }
    $("#time").oninput = render;
    for (const side of ["A", "B"]) wire(d, side, render);
    render();
  }
}
function queue() {
  main.innerHTML =
    top(
      "Campanhas",
      "A fila continua em execução com a aba fechada enquanto o serviço estiver ativo.",
      newButton(),
    ) +
    rows(list) +
    section("Comparar estratégias") +
    panel(`<p>Compare estratégias com a mesma missão, semente, número de simulações e recursos. Os indicadores descrevem a exploração numérica.</p>
 <div class="actions" style="margin-top:16px">${btn("Comparar campanhas", "compare", "git-compare-arrows", "", "btn white")}${btn("Testar três estratégias", "benchmark", "workflow", "", "btn white")}</div>`);
}
function compareDialog() {
  const data = list
    .filter((c) => c.state === "done")
    .map((c) => [c.id, brief(c)]);
  if (data.length < 2) return toast("Conclua ao menos duas campanhas.");
  dialog(
    "Comparar estratégias",
    `<form id="compare">${[0, 1, 2].map((i) => `<label>Campanha ${i + 1}<select id="cmp${i}">${opts(i === 2 ? [["", "Opcional"], ...data] : data, i < 2 ? data[i][0] : "")}</select></label>`).join("")}<button class="btn">Comparar</button></form><div id="diff"></div>`,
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
            "Política",
            "Desenhos",
            "Leituras válidas",
            "Desafios",
            "Separados",
            "Pares",
            "MAE linear",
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
        "<p>O MAE compara a família linear nas mesmas reservas, com peso igual por mecanismo. Os desafios diferem entre desenhos. A contagem é descritiva e não promove a estratégia vencedora.</p>";
    } catch (e) {
      fail(e);
    }
  };
}
function evidence(data) {
  return panel(`<div class="headRow"><h3>${esc(data.title)}</h3>${tag(data.fidelity + " · Reanálise", "blue")}</div><p>${esc(data.summary)}</p>${bullet(data.findings)}
 ${table(
   ["Métrica", "Valor", "Unidade"],
   data.metrics.map((m) => [m.label, fmt(m.value, 5), m.unit]),
 )}
 ${
   data.connections?.length
     ? table(
         ["Ligação", "Estado", "Escopo"],
         data.connections.map((c) => [c.link, c.status, c.scope]),
       )
     : ""
 }
 <div class="note"><strong>Limites da evidência</strong>${bullet(data.limitations)}</div>${summary("Fontes e integridade", { fontes: data.sources, sha256: data.dataset_hashes })}`);
}
function proposals(d) {
  if (!d.report) return "";
  return (
    d.report.proposals
      .map((m, i) => {
        const reviews = d.reviews.filter((r) => r.proposal === m.proposal);
        const final = reviews.find((r) => r.stage !== "technical");
        return `<div class="panel pad"><div class="headRow"><strong>${m.line} · ${cfg.names[m.observable]} · ${m.mechanism}</strong>${tag(m.status, m.status === "REFUTADO" ? "red" : m.status === "INCONCLUSIVO" ? "gray" : "blue")}</div>
  <p><code>${esc(m.formula)}</code></p><p>${esc(m.decision)}</p>
  <p><small>MAE do candidato ${fmt(m.mae, 6)} · MAE de referência ${fmt(m.baseline_mae, 6)} · Teste sintético</small></p>
  ${reviews.map((r) => `<p><strong>${human[r.stage]}</strong> · ${esc(r.actor)} · ${esc(r.note)}</p>`).join("")}
  ${summary("Equação, reserva e resíduos", m)}
  ${final ? "" : `<div class="actions" style="margin-top:15px">${m.status === "EXPLORATÓRIO" ? (reviews.length ? btn("Aprovar como comparador", "approve", "check", i) : btn("Como revisar", "technical", "clipboard-check", i, "btn white")) : ""}${btn("Rejeitar", "reject", "x", i, "btn danger")}</div>`}</div>`;
      })
      .join("") ||
    panel("A campanha não reuniu níveis suficientes para ajustar um candidato.")
  );
}
function selectCampaign(current, where) {
  const completed = list.filter((c) => c.state === "done");
  return `<div class="controls"><label>Campanha<select id="choose">${opts(
    completed.map((c) => [c.id, brief(c)]),
    current,
  )}</select></label>${go("Ver registro", where + "/" + current)}</div>`;
}
async function review(uid, token) {
  const c = list.find((c) => c.id === uid && c.state === "done") || latest();
  const d = c ? await api("campaigns/" + c.id) : null;
  if (token !== gen) return;
  active = d;
  main.innerHTML =
    top(
      "Revisão de modelos",
      "Equações candidatas geradas em processo isolado.",
    ) +
    (d
      ? selectCampaign(d.id, "campanhas") +
        `<div class="note">As equações aproximam respostas sintéticas. A adoção como comparador exige um parecer técnico independente e uma decisão humana separada.</div>` +
        proposals(d)
      : panel("Conclua uma campanha para revisar seus candidatos."));
  if (d)
    $("#choose").onchange = (e) =>
      (location.hash = "revisao/" + e.target.value);
}
function decide(action, i) {
  const m = active.report.proposals[i];
  if (action === "technical") {
    dialog(
      "Parecer técnico",
      `<p>O revisor independente deve conferir a equação, a separação de dados e os resíduos. Registre o parecer pela CLI no ambiente autorizado.</p><pre>python -m retina_campaigns review ${active.id} ${m.proposal} technical --actor "Nome do revisor" --note "Parecer fundamentado"</pre><p>Após o registro, recarregue a campanha. Uma pessoa diferente poderá aprovar o uso como comparador.</p>`,
    );
    return;
  }
  const stage = action === "approve" ? "approved" : "rejected";
  dialog(
    human[stage],
    `<form id="decision"><p>${esc(m.formula)}</p><div class="tip">Decisão definitiva neste registro. A aprovação se aplica somente a comparações em campanhas futuras.</div>
  <label>Responsável<input name="actor" required minlength="2" maxlength="120"></label>
  <label>Justificativa<textarea name="note" required minlength="2" maxlength="800"></textarea></label>
  <button class="btn">Registrar decisão</button></form>`,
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
  if (live(d)) tools.push(btn("Pausar", "pause", "pause", id));
  if (d.state === "paused") tools.push(btn("Retomar", "resume", "play", id));
  if (live(d) || d.state === "paused")
    tools.push(btn("Cancelar", "cancel", "square", id, "btn danger"));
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
        "Cancelar série",
        "cancel-series",
        "square",
        d.cadence.series,
        "btn danger",
      ),
    );
  if (r)
    tools.push(
      btn("Reexecutar", "replay", "rotate-ccw", id, "btn white"),
      `<a class="btn" download="campanha-${id.slice(0, 8)}.zip" href="/v2/export/${id}.zip">${icon("download")} Exportar ZIP</a>`,
    );
  const trialRows = d.trials
    .map(
      (t, i) =>
        `<button class="row" data-action="trial" data-key="${i}"><div><strong>${trialName(t, i)}</strong><small>${esc(t.analysis.decision)} · ${t.n} leituras</small></div>${icon("chevron-right")}</button>`,
    )
    .join("");
  main.innerHTML =
    top(
      title(p.mission),
      cfg.missions[p.mission].question,
      `<div class="actions">${tools.join("")}</div>`,
    ) +
    panel(`<div class="headRow"><div class="line">${state(d.state)}<strong>${d.count} de ${p.limit} simulações</strong></div><code>${d.id.slice(0, 12)}</code></div>
 ${d.cadence ? `<p>Série ${d.cadence.series.slice(0, 7)} · Ciclo ${d.cadence.cycle} de ${d.cadence.total} · Intervalo de ${d.cadence.hours} h após a conclusão de cada campanha.</p>` : ""}
 <div class="progress"><i style="width:${(100 * d.count) / p.limit}%"></i></div>
 <small>${cfg.policies[p.policy]} · Semente ${p.seed} · ${p.replicas} réplicas · CPU ${fmt(d.cpu, 2)} / ${p.cpu} s · ${fmt(d.bytes / 1048576, 2)} / ${p.disk_mb} MiB</small>
 <p>${esc(d.reason || d.planned?.reason || "Aguardando o executor.")}</p>${r && d.parent ? "<p>Reprodução idêntica ao relatório original.</p>" : ""}`) +
    (r
      ? section("Conclusões do agente", tag("F1 · Sintético", "purple")) +
        panel(
          `${bullet(r.synthetic)}<div class="tip">${esc(r.caution)}</div><div class="actions">${go("Explorar na Matrix", "matrix/" + id, "btn white")}${go("Revisar " + r.proposals.length + " candidatos", "revisao/" + id)}</div>${summary("Sensibilidade e comparadores", { sensibilidade: r.sensitivity, comparadores: r.prior_comparison })}`,
        ) +
        section("Próximas investigações") +
        panel(bullet(r.next)) +
        (r.reading
          ? section(
              "Leituras sugeridas",
              go("Abrir biblioteca", "biblioteca"),
            ) +
            '<div class="note">Busca automática por “' +
            esc(r.reading.query) +
            "”. Os artigos ainda não foram avaliados pelo laboratório.</div>" +
            papers(r.reading.papers)
          : "")
      : "") +
    section("Simulações e decisões") +
    `<div class="panel">${trialRows || '<p class="pad">Nenhuma medição concluída.</p>'}</div>` +
    (r
      ? section("Confronto com dados publicados") + evidence(r.evidence)
      : "") +
    section("Caderno da campanha") +
    panel(`<p>Plano <code>${d.seal}</code></p><p>Resultado <code>${d.checksum || "Pendente"}</code></p>${summary("Protocolo, modelos e ambiente", { plano: d.plan, identidade: d.identity, comparadores: d.approved })}
 <details><summary>Histórico e justificativas</summary>${d.events.map((v) => `<p><small>${date(v.at)} · ${human[v.action] || v.action}</small><br>${esc(v.note)}</p>`).join("")}</details>`);
}
function trial(i) {
  const t = active.trials[i],
    h = t.design.challenge;
  dialog(
    trialName(t, +i),
    `<p>${esc(t.design.reason)}</p><div class="tip">${esc(t.analysis.decision)} Simulação sintética.</div>
 ${
   h
     ? `<h3>Previsão congelada</h3><p>${esc(h.question)}</p>
 <p>Constante ${fmt(h.constant)} · Interpolada ${fmt(h.linear)} · Leitura ${fmt(t.test.value)}</p>
 <p><strong>${esc(t.test.decision)}</strong> · Ganho ${fmt(t.test.gain)} u.a.</p><small>${esc(h.rule)}</small>`
     : ""
 }
 ${readout(active, i, channel(t), 4)}${summary("Médias, intervalos e identidade", t)}`,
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
      "Descobertas",
      "Consulte também hipóteses refutadas, resultados negativos e limites das medições.",
      newButton(k),
    ) +
    '<div class="segment">' +
    order
      .map((id) =>
        btn("Missão " + id, "evidence", "", id, k === id ? "active" : ""),
      )
      .join("") +
    "</div>" +
    section(title(k)) +
    evidence(data) +
    (d
      ? section("Última campanha", go("Ver relatório", "campanhas/" + d.id)) +
        panel(
          tag("F1 · Simulação sintética", "purple") +
            bullet(d.report.synthetic) +
            (d.report.proposals.length
              ? "<p>" +
                Object.entries(d.report.candidate_counts)
                  .map(([k, v]) =>
                    tag(k + " · " + v, k === "REFUTADO" ? "red" : "gray"),
                  )
                  .join(" ") +
                "</p>"
              : "") +
            '<div class="tip">' +
            esc(d.report.caution) +
            "</div>" +
            go("Ver equações e resíduos", "revisao/" + d.id),
        )
      : "") +
    '<div class="note">F1 registra simulações. F2 identifica reanálises de observações publicadas. A concordância com o próprio simulador não valida uma previsão em pacientes.</div>';
}
function papers(matches) {
  return (
    matches
      .map(
        (
          m,
        ) => `<article class="article"><a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer"><strong>${esc(m.title)}</strong> ${icon("external-link")}</a>
 <p>${esc(m.author)} · ${esc(m.journal)} · ${m.year}</p><small>PMID ${esc(m.pmid)} ${m.preprint ? " · Pré-publicação" : ""} · ${esc(m.topics)}</small></article>`,
      )
      .join("") || panel("Nenhum título encontrado. Experimente menos termos.")
  );
}
function library(token) {
  main.innerHTML =
    top(
      "Biblioteca",
      "Busque no acervo local por título, autor, tema ou PMID.",
    ) +
    `<form id="search"><div class="controls"><label>Termos de busca<input id="query" placeholder="Ex. rodopsina, energia, cones" maxlength="120" type="search"></label>
 <button class="btn">${icon("search")} Buscar</button></div></form>
 <div class="note">Até 30 registros por consulta. Abrir no PubMed requer conexão. As referências sugerem leituras e não integram automaticamente a evidência do motor.</div><div id="results"></div>`;
  let searchId = 0;
  async function search(e) {
    e?.preventDefault();
    const mine = ++searchId;
    $("#results").textContent = "Consultando o acervo…";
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
      section(enabled ? "Disponíveis" : "Aguardando dados ou validação") +
      '<div class="panel">' +
      rows +
      "</div>"
    );
  });
  main.innerHTML =
    top(
      "Instrumentos",
      "Abra uma ficha para conferir o que o equipamento mede e onde se aplicam os limites.",
      btn("Controles de RHO", "audit", "activity", "", "btn white"),
    ) + blocks.join("");
}
function guide() {
  dialog(
    "Guia do laboratório",
    `<h3>1. Escolha a missão</h3><p>Comece com energia para comparar cinco modelos. A estratégia adaptativa seleciona novos ensaios a partir das leituras anteriores. O limite de simulações vale por campanha.</p>
 <h3>2. Acompanhe as decisões</h3><p>Abra a campanha para consultar o desenho, a previsão e as medições de cada ensaio. O serviço pode continuar com a aba fechada. Você pode pausar e retomar pela mesma tela.</p>
 <h3>3. Compare as leituras</h3><p>Na Matrix 3D, gire o corte e altere o tempo virtual. A curva mostra a média entre réplicas. A faixa sombreada representa a dispersão das leituras.</p>
 <h3>4. Revise os limites</h3><p>Consulte Descobertas para ver evidências externas e Revisão para conferir as equações propostas. Use Exportar ZIP para reproduzir a campanha. As conclusões são computacionais e não orientam tratamentos.</p>
 <div class="actions">${go("Ver campanhas", "campanhas")}${go("Abrir Matrix", "matrix")}</div>`,
  );
}
function benchmark() {
  dialog(
    "Testar três estratégias",
    `<form id="benchmark"><label>Missão<select id="benchkey">${opts(
      order.map((k) => [k, k + " · " + title(k)]),
      "B",
    )}</select></label>
 <p>O agente executará três campanhas com os mesmos parâmetros iniciais. A seleção dos experimentos seguirá as estratégias adaptativa, grade fixa e aleatória.</p><div class="tip" id="cost"></div>
 <button class="btn">Iniciar três campanhas</button></form>`,
  );
  function cost() {
    const p = cfg.missions[$("#benchkey").value].defaults;
    $("#cost").textContent =
      `Até ${p.limit * 3} simulações · ${p.replicas} réplicas · Semente ${p.seed} · Até ${3 * p.disk_mb} MiB.`;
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
      toast("Três campanhas na fila. Compare os resultados quando terminarem.");
    } catch (e) {
      modal.close();
      await route(false);
      toast(n + " de 3 campanhas criadas. " + e.message);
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
      return (location.hash = "descobertas/" + k);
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
           ["Grandeza", "Especificação"],
           [
             ["Leitura", cfg.names[x.observable] || x.observable],
             ["Unidade", x.unit],
             ["Resolução", fmt(x.resolution)],
             ["Faixa", x.dynamic_range?.join(" – ") || "—"],
             ["Limite de detecção", fmt(x.lod)],
             ["Incerteza", fmt(x.uncertainty)],
             ["Capacidade", fmt(x.capacity)],
           ],
         )
       : ""
   }
   ${summary("Contrato do instrumento", x)}`,
      );
    }
    case "audit": {
      const token = gen,
        data = await api("instruments/rho");
      if (token === gen) dialog("Controles de RHO", evidence(data));
      return;
    }
    case "cancel-series": {
      if (
        !confirm("Cancelar todos os ciclos ainda não concluídos desta série?")
      )
        return;
      const result = await api("series/" + k + "/cancel", {});
      await route(false);
      toast(result.cancelled + " ciclos cancelados.");
      return;
    }
    case "pause":
    case "resume":
    case "cancel":
    case "replay": {
      if (
        a === "cancel" &&
        !confirm(
          "Cancelar de forma definitiva? As medições concluídas continuarão no histórico." +
            (active?.cadence
              ? " Os próximos ciclos desta série serão bloqueados."
              : ""),
        )
      )
        return;
      pausePoll = true;
      b.disabled = true;
      try {
        const d = await api("campaigns/" + k + "/" + a, {});
        if (a === "replay") location.hash = "campanhas/" + d.id;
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
  if (!Object.hasOwn(nav, page)) page = "pesquisador";
  if (!/^(?:[a-f0-9]{32}|[ABCD])$/.test(item)) item = "";
  try {
    if (!cfg) cfg = await api("config");
    await refresh();
    if (gen !== token) return;
    navigation();
    switch (page) {
      case "pesquisador":
        return await home(token);
      case "matrix":
        return await matrix(item, token);
      case "campanhas":
        return item ? await campaign(item, token) : queue();
      case "descobertas":
        return await discoveries(item, token);
      case "revisao":
        return await review(item, token);
      case "biblioteca":
        return library(token);
      case "instrumentos":
        return instruments();
    }
  } catch (e) {
    if (token === gen)
      main.innerHTML = panel(
        `<h3>Não foi possível abrir a página</h3><p>${esc(e.message)}</p>${go("Voltar ao início", "pesquisador")}`,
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
        if (page === "campanhas") {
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
          page === "pesquisador" &&
          before.find((c) => c.state === "done")?.id !== latest()?.id
        )
          await route(false);
      }
    }
  } catch (e) {
    $("#server").textContent = "Sem conexão";
    $("#server").className = "";
  } finally {
    setTimeout(poll, list.some(live) ? 900 : 5000);
  }
}
route().then(() => setTimeout(poll, 1200));
