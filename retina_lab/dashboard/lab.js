"use strict";
const $ = (q) => document.querySelector(q);
const main = $("main"),
  modal = $("dialog");
const pages = {
  bancada: ["Bancada", "microscope"],
  projetos: ["Projetos", "folders"],
  experimentos: ["Experimentos", "flask-conical"],
  analises: ["Análises", "chart-no-axes-combined"],
  caderno: ["Caderno", "notebook-text"],
};
const icons = {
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
  trafego: "Tráfego",
  sinal: "Sinalização",
  abundancia: "Abundância",
  A: "ATP",
  N: "Fração NAD+",
  marcador: "Marcador",
  sobrevivencia: "Sobrevivência",
  cenario: "Cenário",
  rival: "Rival",
  controle: "Controle",
};
const labels = { A: "Rodopsina", B: "Energia", C: "Glia" };
const colors = { cenario: "#00897b", controle: "#637289", rival: "#8657c9" };
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const fmt = (n) =>
  n == null ? "—" : n.toLocaleString("pt-BR", { maximumFractionDigits: 5 });
const icon = (name) =>
  `<svg class="ic" aria-hidden="true"><use href="icons.svg#${name}"/></svg>`;
const btn = (text, action, img = "arrow-right", cl = "btn", id = "") =>
  `<button class="${cl}" data-action="${action}" data-id="${id}">${img ? icon(img) : ""}${text}</button>`;
const go = (text, path) =>
  `<a class="link" href="#${path}">${text} ${icon("arrow-right")}</a>`;
const raw = (title, data) =>
  `<details><summary>${title}</summary><pre>${esc(JSON.stringify(data, null, 2))}</pre></details>`;
const statusTag = (s) =>
  `<span class="status ${s === "BLOQUEADO" ? "block" : s === "SINTÉTICO" ? "syn" : ""}">${s[0] + s.slice(1).toLowerCase()}</span>`;
const section = (title, right = "") =>
  `<div class="section"><h2>${title}</h2>${right}</div>`;
const head = (title, subtitle, right = "") =>
  `<div class="topline"><div><h1>${title}</h1><p>${subtitle}</p></div>${right}</div>`;
const dl = (pairs) =>
  `<dl>${Object.entries(pairs)
    .map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v ?? "Não definido")}</dd>`)
    .join("")}</dl>`;
const newButton = () => btn("Novo experimento", "design", "plus");
let db,
  timer,
  filter = "Todos",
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
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }
    : {};
  const response = await fetch("/api" + route, options);
  const data = await response.json();
  if (!response.ok) throw Error(data.error || "Falha na execução");
  return data;
}
function fail(error) {
  if (modal.open) $(".error").textContent = error.message;
  else notify(error.message);
}
function openDialog(title, html) {
  modal.innerHTML = `<div class="topline"><h2 id="modal-title">${title}</h2><button aria-label="Fechar" data-action="close" class="iconBtn">${icon("x")}</button></div>${html}<p role="alert" class="error"></p>`;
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
    <div class="label"><i class="led"></i>Projeto ativo</div>
    <h1>Retinose pigmentar</h1>
    <div class="stats"><span>${icon("dna")}${keys.length} linhas de pesquisa</span><span>${icon("microscope")}${db.instruments.filter((i) => i.operational).length} instrumentos ativos</span><span>${icon("database")}${db.ledger.registro.length} registros</span></div>
    <div class="actions">${btn("Novo experimento", "design", "plus", "btn light")}<a class="btn ghost" href="#projetos">Ver projeto ${icon("arrow-up-right")}</a></div>
  </section>`;
}
function cards() {
  return `<div class="grid">${keys
    .map(
      (k) => `
  <button class="card" data-action="line" data-id="${k}" style="--accent:var(--${{ A: "teal", B: "blue", C: "violet" }[k]})">
    <img alt="" class="art" src="${k}.webp"><span class="tag">Experimento ${k}</span>
    <div><h3>${db.lines[k].title} ${icon("arrow-up-right")}</h3>
    <p>${db.lines[k].hypothesis}</p>
    <span class="meta">${icon("microscope")}${db.protocols[k].instrument_ids.length} instrumentos <b>·</b> ${icon("file-text")}Protocolo v1.0</span></div>
  </button>`,
    )
    .join("")}</div>`;
}
function instruments() {
  const search = $("#search").value.toLowerCase();
  const list = db.instruments.filter(
    (i) =>
      (filter === "Todos" ||
        (filter === "Ativos" && i.operational) ||
        (filter === "Bloqueados" && !i.operational)) &&
      (i.name + " " + i.station + " " + i.observable)
        .toLowerCase()
        .includes(search),
  );
  $("#catalog").innerHTML =
    list
      .map(
        (i) => `<button class="listRow" data-action="device" data-id="${i.id}">
    <span class="symbol">${icon(icons[i.station])}</span><div><strong>${i.name}</strong><small>${i.station}</small></div>
    ${statusTag(i.status)}${icon("chevron-right")}</button>`,
      )
      .join("") || '<div class="pad">Nenhum instrumento encontrado.</div>';
}
function bench() {
  main.innerHTML =
    hero() +
    section("Linhas de pesquisa", go("Ver experimentos", "experimentos")) +
    cards() +
    section(
      "Instrumentos virtuais",
      `<div class="tabs">${["Todos", "Ativos", "Bloqueados"].map((f) => btn(f, "filter", "", f === filter ? "active" : "", f)).join("")}</div>`,
    ) +
    `<div class="filters"><input id="search" type="search" aria-label="Buscar instrumentos" placeholder="Buscar instrumento ou estação"></div><div class="panel" id="catalog"></div>
   <p style="margin-top:14px"><small>As ilustrações são conceituais. A estação de computação e a fila ficam em Experimentos.</small></p>`;
  $("#search").oninput = instruments;
  instruments();
}
function device(id) {
  const i = db.instruments.find((item) => item.id === id);
  const key = keys.find((k) => db.protocols[k].instrument_ids.includes(id));
  let action = "";
  if (key)
    action = btn(
      "Configurar experimento " + key,
      "design",
      "settings-2",
      "btn",
      key,
    );
  else if (i.operational)
    action = `<a class="btn" href="#analises/${{ rous: "A", ratio: "B", rna: "C" }[id]}">Ver reanálise ${icon("arrow-right")}</a>`;
  openDialog(
    i.name,
    `${statusTag(i.status)}<p>${i.station}</p>
   ${
     i.operational
       ? dl({
           Observável: names[i.observable] || i.observable,
           Unidade: i.unit,
           Capacidade: i.capacity + (key ? " amostras" : " registros"),
           Resolução: i.resolution,
           Faixa: i.dynamic_range?.join(" a "),
           "Limite de detecção": i.lod,
           "Erro máximo": i.uncertainty,
           "Duração virtual": i.duration
             ? i.duration + " turno por lote"
             : "Leitura de arquivo",
         })
       : ""
   }
   <strong>${i.operational ? "Fonte e configuração" : "Requisito para ativação"}</strong><p style="overflow-wrap:anywhere">${i.source}</p>${action}`,
  );
}
function evidence(k) {
  const line = db.lines[k];
  return `<p><strong>${line.hypothesis}</strong></p>${dl({ "A favor": line.support, "Em contrário": line.against, Lacuna: line.missing })}
    <div class="actions">${btn("Configurar simulação", "design", "settings-2", "btn", k)}${go("Ver reanálise", "analises/" + k)}</div>`;
}
function projects() {
  main.innerHTML =
    head(
      "Retinose pigmentar",
      "Projeto ativo · Evidências e hipóteses das Fases 1 a 5",
      newButton(),
    ) +
    keys
      .map(
        (k) =>
          `<article class="panel pad"><h3>${k} · ${db.lines[k].title}</h3>${evidence(k)}</article>`,
      )
      .join("") +
    section("Próximas investigações") +
    `<div class="panel pad"><p>Prioridade de investigação em 30 pontos. Cada fator recebe de 0 a 3. Um valor maior em economia indica menor custo. A pontuação não mede eficácia.</p>${raw("Pesos da soma", db.weights)}
   ${db.planner.map((r) => `<details><summary>${r.score}/30 · ${r.title}</summary><p>${statusTag(r.status)} ${r.reason}</p>${dl(r.factors)}</details>`).join("")}</div>` +
    section("Hipóteses históricas") +
    `<div class="panel pad">${db.ledger.hipoteses.map((h) => `<details><summary>${h.id}</summary><p>${h.motivo}</p><small>PMID · ${h.pmids}</small></details>`).join("")}</div>`;
}
function design(k = "A", p = null) {
  p = p || db.protocols[k];
  openDialog(
    "Novo experimento",
    `<form id="design">
    <label>Linha de pesquisa<select id="key">${keys.map((id) => `<option value="${id}" ${k === id ? "selected" : ""}>${id} · ${db.lines[id].title}</option>`).join("")}</select></label>
    ${statusTag("SINTÉTICO")}<p>${p.research_question}</p>
    ${k === "B" ? `<label>Mecanismo<select id="mech">${["M0 · Simples", "M1 · Carbono", "M2 · Redox", "M3 · Combinado", "M4 · Capacidade"].map((v, i) => `<option value="M${i}" ${p.mechanism === "M" + i ? "selected" : ""}>${v}</option>`).join("")}</select></label>` : ""}
    <label>${p.intervention_or_parameter_change.name} (0 a ${k === "B" ? "1" : "0,5"})<input id="strength" type="number" step="any" min="0" max="${k === "B" ? 1 : 0.5}" required value="${p.intervention_or_parameter_change.strength}"></label>
    <div class="duo"><label>Réplicas virtuais<input type="number" min="2" max="32" id="replicas" value="${p.resource_budget.replicas}" required></label>
    <label>Semente<input type="number" min="0" max="2147483647" id="seed" value="${p.seed}" required></label></div>
    <label>Observações em tempo virtual
    <select id="schedule">${[...new Set([p.observation_schedule.join(","), "0,1,2,3,4", "0,2,4", "0,4"])].map((x) => `<option value="${x}">${x.split(",").join(" · ")} τ</option>`).join("")}</select></label>
    <small>Controle pareado · ${p.instrument_ids.length} instrumentos</small>
    <div class="tip">${p.falsification_criterion} As réplicas não aumentam a amostra real.</div>
    <details><summary>Plano e parâmetros fixos</summary><pre id="frozen"></pre></details>
    <button class="btn" type="submit">${icon("play")}Executar simulação</button>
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
async function processQueue() {
  location.hash = "experimentos";
  if (busy) {
    experiments();
    return;
  }
  busy = true;
  let last;
  while (queue.length) {
    experiments();
    try {
      last = await api("/run", queue[0]);
      db.history = await api("/history");
    } catch (e) {
      fail(e);
    }
    queue.shift();
  }
  busy = false;
  if (location.hash === "#experimentos") {
    if (last) location.hash = "experimentos/" + last.manifest.id;
    else experiments();
  }
}
const stamp = (h) =>
  new Date(h.utc).toLocaleString("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
  });
const config = (p) =>
  `${p.model_id === "B" ? p.mechanism + " · " : ""}Δ ${fmt(p.intervention_or_parameter_change.strength)} · ${p.resource_budget.replicas} réplicas · ${p.observation_schedule.length} etapas · Semente ${p.seed}`;
function history() {
  return `<div class="panel">${
    db.history
      .map(
        (
          h,
        ) => `<a class="listRow" href="#experimentos/${h.id}"><img class="mini" alt="" src="${h.protocol.model_id}.webp">
  <div><strong>${db.lines[h.protocol.model_id].title}</strong><small>${config(h.protocol)}</small><small>${stamp(h)} · ${h.id.slice(0, 10)}</small></div>${statusTag(h.completed ? "CONCLUÍDO" : "PAUSADO")}${icon("chevron-right")}</a>`,
      )
      .join("") ||
    '<div class="pad"><h3>Nenhuma execução registrada</h3><p>Configure um cenário para iniciar o histórico local.</p>' +
      newButton() +
      "</div>"
  }</div>`;
}
function experiments() {
  main.innerHTML =
    head(
      "Experimentos",
      "Simulações sintéticas com protocolos versionados.",
      newButton(),
    ) +
    `<div class="panel pad"><div class="row">${icon("cpu")}<strong>Fila de execução</strong> ${statusTag(queue.length ? "EM EXECUÇÃO" : "LIVRE")}</div><p>Um trabalho por vez · Até 32 réplicas · 1.024 leituras por trabalho</p>
   ${queue.map((p, i) => `<p>${i ? "Na fila" : "Executando"} · ${db.lines[p.model_id].title} · ${config(p)}</p>`).join("")}</div>` +
    section("Histórico de simulações") +
    history() +
    section("Protocolos disponíveis") +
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
    `<svg class="chart" role="img" aria-label="Média e intervalo empírico de ${names[obs]} em unidades arbitrárias" viewBox="0 0 592 280">
    ${[0, 1, 2, 3, 4]
      .map(
        (t) => `<path d="M52 ${Y(t / 4)}H556" stroke="#d8e4e6"/>
      <g fill="#59707b" font-size="14"><text x="36" y="${Y(t / 4) + 4}" text-anchor="end">${fmt(t / 4)}</text>
      <text x="${X(t)}" y="260" text-anchor="middle">${t} τ</text></g>`,
      )
      .join("")}${lines}</svg>
    <div class="legend">${p.comparison_groups.map((g) => `<span><i style="background:${colors[g]}"></i>${names[g]}</span>`).join("")}</div>
    <small>Médias e intervalo empírico de 95% em u.a. · Tempo virtual τ. Lacunas indicam leituras indisponíveis ou censuradas.</small>
    <details><summary>Leituras por etapa</summary><div class="scroll"><table><thead><tr><th>Grupo</th><th>τ</th><th>Média</th><th>2,5%</th><th>97,5%</th><th>n</th></tr></thead><tbody>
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
    `<div class="actions" style="margin-bottom:20px">${go("Experimentos", "experimentos")}${statusTag("SINTÉTICO")}<code>${uid.slice(0, 12)}</code></div>` +
    head(
      db.lines[k].title,
      config(p),
      `<div class="actions">${btn("Alterar configuração", "edit", "settings-2", "btn neutral", uid)}
    ${btn(job.completed ? "Reexecutar" : "Retomar", job.completed ? "replay" : "resume", "rotate-ccw", "btn", uid)}</div>`,
    );
  if (!a) {
    main.innerHTML += `<p>Checkpoint em τ = ${job.events.at(-1).time}. Análise disponível após a última etapa.</p>`;
    return;
  }
  main.innerHTML += `<div class="duo split"><article class="panel pad"><div class="result" style="margin-top:0"><h3>Observações</h3>
    <select id="obs" aria-label="Observável">${Object.keys(a.contrasts)
      .map(
        (x) =>
          `<option value="${x}" ${x === a.endpoint ? "selected" : ""}>${names[x]}</option>`,
      )
      .join("")}</select></div><div id="plot"></div></article>
    <article class="panel pad" style="margin-top:0"><h3>${a.decision}</h3><p>${p.research_question}</p><strong>Δ final · Cenário menos ${k === "C" ? "rival" : "controle"}</strong>
    ${dl(Object.fromEntries(Object.entries(a.contrasts).map(([key, v]) => [names[key], v.n ? `${fmt(v.mean)} [${fmt(v.low)}, ${fmt(v.high)}] · n=${v.n}` : "Sem pares válidos"])))}
    <div class="tip">${a.interpretation} ${p.falsification_criterion}</div>${go("Confrontar com evidências", "analises/" + k)}</article></div>
    ${section("Comparar configurações")}<div class="panel pad">
    ${
      others.length
        ? `<label>Segunda execução<select id="other">${others.map((h) => `<option value="${h.id}">${config(h.protocol)} · ${h.id.slice(0, 8)}</option>`).join("")}</select></label>
    ${btn("Comparar", "compare", "git-compare-arrows", "btn", uid)}<div id="diff"></div>`
        : `<p>Execute outra configuração desta linha para comparar os contrastes finais.</p>${btn("Criar variação", "edit", "plus", "btn neutral", uid)}`
    }</div>
    ${section("Registro de execução", `<a class="btn neutral" href="/api/export/${uid}.zip" download="retina-${uid.slice(0, 10)}.zip">${icon("download")} Exportar pacote</a>`)}
    <div class="panel pad"><p>${job.events.length} etapas · ${job.clock} turnos virtuais · ${job.readings.length} leituras</p>
    ${raw("Protocolo congelado", p)}${raw("Eventos e dependências", job.events)}${raw("Medições e controle de qualidade", job.readings)}
    ${raw("Identidade, ambiente e hashes", { ...job.manifest, sha256: job.sha256 })}</div>`;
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
      "Análises",
      "Reanálises exploratórias de dados publicados. Escalas separadas por unidade.",
    ) +
    `<div class="tabs" style="margin-bottom:18px">${keys.map((id) => btn(labels[id], "analysis", "", k === id ? "active" : "", id)).join("")}</div>
    <div class="panel pad"><div class="row"><h2>${db.lines[k].title}</h2>${statusTag("EXPLORATÓRIO")}</div>
    <p>${esc(data.summary)}</p>
    <div class="bars">${data.metrics
      .map((m) => {
        const scale = Number(m.scale ?? maxima[m.unit]);
        const width = Number.isFinite(scale) && scale > 0 ? (100 * Math.abs(m.value)) / scale : 0;
        return `<span>${esc(m.label)}</span><div><i style="width:${width}%;background:${m.value < 0 ? "#9269cb" : "var(--teal)"}"></i></div><strong>${fmt(m.value)}<br><small>${esc(m.unit)}</small></strong>`;
      })
      .join("")}</div>
    <small>Barras em magnitude por unidade. Roxo indica valor negativo. Para erro absoluto, menor é melhor.</small>
    ${section("Limitações e resultados negativos")}
    <ul>${data.limitations.map((l) => `<li>${esc(l)}</li>`).join("")}</ul>
    <div class="tip">${db.lines[k].missing}</div>
    ${raw("Controles, previsões e incerteza", data.details)}${raw("Leitor e fontes verificadas", { ...data.reader, hashes: data.dataset_hashes })}
    <div class="actions">${btn("Recalcular análise", "analysis", "rotate-ccw", "btn neutral", k)}${btn("Simular cenário", "design", "play", "btn", k)}</div></div>`;
}
function notebook() {
  main.innerHTML =
    head(
      "Caderno de laboratório",
      "Protocolos, referências e histórico local",
      go("Ver análises", "analises"),
    ) +
    `<div class="panel pad"><h3>Retina Lab Engine · ${db.version}</h3><p>Base de evidências · <code>${db.base}</code></p>
    ${keys.map((k) => raw(k + " · " + db.lines[k].title + " · v1.0", db.protocols[k])).join("")}</div>` +
    section("Registro de evidências") +
    `<div class="panel pad"><input type="search" id="lookup" aria-label="Filtrar registros" placeholder="Filtrar por gene, estudo ou estado"><div id="records"></div>
    ${raw("Atlas mutacional e referências estruturais", { genes: db.ledger.atlas, estrutura: db.ledger.estrutura })}
    ${raw("IDUA · EPR e cobertura", db.ledger.idua)}
    ${raw("PIONEER · limites de concordância", db.ledger.recuperacao)}</div>` +
    section("Histórico") +
    history();
  $("#lookup").oninput = () => {
    const records = db.ledger.registro.filter((r) =>
      JSON.stringify(r)
        .toLowerCase()
        .includes($("#lookup").value.toLowerCase()),
    );
    $("#records").innerHTML = raw(
      records.length + " registros · abrir lista",
      records,
    );
  };
  $("#lookup").oninput();
}
async function route() {
  if (modal.open) modal.close();
  const token = ++version;
  let [page, id] = location.hash.slice(1).split("/");
  if (!Object.hasOwn(pages, page)) page = "bancada";
  document.title = "Retina Lab · " + pages[page][0];
  $("nav").innerHTML = Object.entries(pages)
    .map(
      ([slug, [title, img]]) =>
        `<a href="#${slug}" ${slug === page ? 'aria-current="page" class="active"' : ""}>${icon(img)}${title}</a>`,
    )
    .join("");
  window.scrollTo(0, 0);
  if (page === "bancada") return bench();
  if (page === "projetos") return projects();
  if (page === "caderno") return notebook();
  if (page === "experimentos" && !id) return experiments();
  main.innerHTML = "<p>Verificando fontes e resultados…</p>";
  if (page === "analises") return analyses(keys.includes(id) ? id : "A", token);
  if (!/^[0-9a-f]{64}$/.test(id)) return experiments();
  return result(id, token);
}
async function action(type, id, b) {
  switch (type) {
    case "guide":
      return openDialog(
        "Guia do laboratório",
        `<p>Na bancada, selecione uma linha para consultar a hipótese ou abrir o formulário. As imagens são ilustrações conceituais.</p>
    <p><b>Experimentos</b> executa cenários sintéticos em tempo virtual. Varie um parâmetro, mantenha a semente e compare duas execuções.</p>
    <p><b>Análises</b> recalcula resultados a partir dos arquivos publicados. Os testes bloqueados aguardam evidências.</p>
    <p><b>Caderno</b> reúne protocolos, fontes e histórico. Abra um resultado para reexecutar ou baixar o pacote. Mesmas entradas reutilizam o mesmo registro.</p>
    <small>Uso exclusivo em pesquisa computacional. Nenhum cenário demonstra eficácia terapêutica.</small>`,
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
      if (location.hash === "#analises/" + id) {
        await route();
        notify("Análise recalculada com fontes verificadas.");
      } else location.hash = "analises/" + id;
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
      return notify("Reprodução idêntica · SHA-256 conferido.");
    case "compare": {
      const data = await api("/compare", { a: id, b: $("#other").value });
      $("#diff").innerHTML =
        "<p>Diferença dos contrastes finais em u.a. · segunda menos atual</p>" +
        dl(
          Object.fromEntries(
            Object.entries(data.difference).map(([k, v]) => [names[k], fmt(v)]),
          ),
        ) +
        raw("O que mudou", data.changes);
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
    $(".connect").textContent = "Motor indisponível";
    main.textContent = "Erro ao iniciar o laboratório. " + e.message;
  });
