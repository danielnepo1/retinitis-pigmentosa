import { createVolume, palette } from "./volume.js";
import { renderStudies } from "./scientist.js";
const $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
const main = $("main"),
  tabs = {
    anatomia: "Anatomia",
    rho: "RHO",
    energia: "Energia",
    funcao: "Função",
    tecidos: "Tecidos",
    progressao: "Progressão",
    validacao: "Validação",
    cientista: "Estudos do Cientista",
    origens: "Investigação causal",
  };
const names = {
  oct: "Contornos manuais",
  oct_auto: "Segmentação automática",
  rho: "Rodopsina",
  energy: "Metabolismo",
  erg: "Eletrorretinograma",
  tissue: "Tecidos e organoides",
  progression: "Progressão sintética",
};
const ico = (id) =>
  `<svg class="icon" aria-hidden="true"><use href="/studio/ui.svg#${id}"/></svg>`;
const dot = (color) => `<i class="dot" style="--c:${color}"></i>`;
const fmt = (v, d = 2) =>
  Number.isFinite(v)
    ? v.toLocaleString("pt-BR", {
        minimumFractionDigits: d,
        maximumFractionDigits: d,
      })
    : "—";

const interval = ([a, b], d = 3) => `${fmt(a, d)} a ${fmt(b, d)}`;
const table = (heads, rows) =>
  `<div class="scroll"><table><thead><tr>${heads.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => "<tr>" + row.map((v) => `<td>${v}</td>`).join("") + "</tr>").join("")}</tbody></table></div>`;
const card = (title, html) =>
  `<section class="card pad"><h3>${title}</h3>${html}</section>`;
const note = (s) =>
  `<div class="note">${ico("circle-alert")}<div>${s}</div></div>`;
const chip = (s, kind = "") => `<span class="chip ${kind}">${s}</span>`;
const stats = (rows) =>
  `<div class="stats">${rows.map(([name, n, unit, detail]) => `<div class="card"><small>${name}</small><div class="metric">${n} <em>${unit}</em></div><small>${detail}</small></div>`).join("")}</div>`;
const section = (title, right = "") =>
  `<div class="sectionhead"><h2>${title}</h2>${right}</div>`;
const limits = (items, sources = "") =>
  card(
    "Alcance e limitações",
    `<ul>${items.map((v) => `<li>${v}</li>`).join("")}</ul><p class="caption">${sources}</p>`,
  );
const select = (id, name, items) =>
  `<label>${name}<select id="${id}">${items.map(([id, title]) => `<option value="${id}">${title}</option>`).join("")}</select></label>`;
const link = (url, title) =>
  `<a class="link" target="_blank" rel="noopener noreferrer" href="${url}">${title}</a>`;
const src = (name, label) =>
  link(
    "https://github.com/danielnepo1/retinose-pigmentar/blob/main/docs/matrix/" +
      name +
      ".md",
    label,
  );
const segments = (id, opts) =>
  `<div id="${id}" class="segment tight">${opts.map((s, i) => `<button aria-pressed="${!i}" class="${i ? "" : "active"}">${s}</button>`).join("")}</div>`;
function toggle(id, fn) {
  const buttons = $$("#" + id + " button");
  buttons.forEach(
    (b, i) =>
      (b.onclick = () => {
        buttons.forEach((k) => {
          k.classList.toggle("active", k === b);
          k.setAttribute("aria-pressed", k === b);
        });
        fn(i);
      }),
  );
}
let state,
  seq = 0,
  dispose,
  timeout,
  poll;
function toast(s) {
  clearTimeout(timeout);
  $("#toast").textContent = s;
  timeout = setTimeout(() => ($("#toast").textContent = ""), 4800);
}
async function api(route, write = false, version = 3) {
  const resp = await fetch(
    `/v${version}/${route}`,
    write
      ? { method: "POST", headers: { "X-Retina": "3" } }
      : { cache: "no-store" },
  );
  if (!resp.ok)
    throw new Error((await resp.json()).error || "Pedido indisponível.");
  return resp.json();
}
function actions(key) {
  const active = state.available.includes(key);
  return `<div class="actions">${active ? `<button class="btn white" data-run="${key}">${ico("rotate-ccw")} Recalcular</button>` : chip("Original ausente", "gray")}<a class="btn" href="/v3/report/${key}" download="matrix-${key}.json">${ico("download")} Exportar JSON</a></div>`;
}
const top = (key, title, message) =>
  `<div class="top"><div><h1>${title}</h1><p>${message}</p></div><div id="actions">${key ? actions(key) : ""}</div></div>`;
function sync() {
  const busy = Object.values(state.jobs).includes("RUNNING");
  for (const b of $$("[data-run]")) {
    b.disabled = busy;
    const status = state.jobs[b.dataset.run];
    b.innerHTML =
      status === "RUNNING"
        ? ico("clock-3") + " Calculando…"
        : ico("rotate-ccw") + " Recalcular";
  }
  for (const b of $$("[data-job]"))
    b.textContent =
      {
        PASS: "Reproduzido",
        FAIL: "Divergência ou falha",
        RUNNING: "Calculando…",
      }[state.jobs[b.dataset.job]] || "Sem recálculo nesta sessão";
  clearTimeout(poll);
  if (busy)
    poll = setTimeout(async () => {
      try {
        const before = state.jobs;
        state = await api("status");
        sync();
        for (const [k, v] of Object.entries(before))
          if (v === "RUNNING" && state.jobs[k] !== "RUNNING")
            toast(
              names[k] +
                (state.jobs[k] === "PASS"
                  ? " · Resultado idêntico ao publicado"
                  : " · Falha no recálculo"),
            );
      } catch {
        toast("Conexão interrompida. Atualize a página.");
      }
    }, 900);
}
document.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-run]");
  if (!b) return;
  b.disabled = true;
  try {
    await api("reproduce/" + b.dataset.run, true);
    state.jobs[b.dataset.run] = "RUNNING";
    sync();
  } catch (err) {
    b.disabled = false;
    toast(err.message);
  }
});
function anatomy(d, a, ticket) {
  const options = state.volumes.map((x, i) => [
    x,
    "Volume " + String(i + 1).padStart(2, "0"),
  ]);
  options.push(["avg", "Média de 12"]);
  const origins = [
    ["manual", "Contornos manuais"],
    ["auto", "Automática · inicial"],
    ["paired", "Automática · exploratória"],
  ];
  const controls = [
    ["out", "zoom-out", "Afastar"],
    ["in", "zoom-in", "Aproximar"],
    ["reset", "rotate-ccw", "Restaurar vista"],
  ];
  const tiles = ["Observação", "Reconstrução", "Erro absoluto"];
  main.innerHTML =
    top(
      "oct",
      "Reconstrução retiniana",
      `OCT5k · ${d.volumes} volumes saudáveis, ${d.scans} cortes e ${d.hidden} cortes ocultos para avaliação.`,
    ) +
    `<div class="grid">
 <section class="scene"><div class="scenehead"><div class="flex"><h3>Volume OCT em 3D</h3>${chip("F2 · Reanálise")}</div>
 <div class="controls">${controls.map(([id, icon, title]) => `<button id="${id}" class="reset" title="${title}" aria-label="${title}">${ico(icon)}</button>`).join("")}</div></div>
 <div id="mesh"></div><div class="legend" id="layers"></div></section>
 <aside class="card pad panel"><div class="cardtop"><h3>Controles de análise</h3>${ico("settings-2")}</div>
 <div class="fields">${select("volume", "Amostra", options)}${select(
   "method",
   "Interpolação",
   [
     ["spline", "Spline cúbica"],
     ["linear", "Linear"],
   ],
 )}</div>
 ${select("origin", "Origem das âncoras", origins)}
 <label><span class="rangeSteps">Corte oculto <b id="cutLabel"></b></span><input id="cut" type="range" min="0" value="0" max="0"></label>
 <label><span class="rangeSteps">Separação visual <b id="spreadLabel">70%</b></span><input id="spread" type="range" min="0" max="150" value="70"></label>
 <div class="call">${ico("move-3d")}<span id="guide">Arraste para girar e selecione uma fronteira para isolá-la. A profundidade indica a ordem dos cortes.</span></div></aside></div>
 ${section("Comparação do corte", segments("display", ["Fronteiras", "Mapa de erro"]) + '<button id="reveal" class="btn white">Ocultar referência</button>')}
 <div class="thirds" id="cutPanels">${tiles.map((s, i) => `<section class="card"><div class="cardtop chartbox"><h3>${s}</h3><small class="letter" id="tag${i}"></small></div><canvas id="graph${i}" width="768" height="336" tabindex="0" aria-label="${s}. Use as setas para mudar a coluna."></canvas><div class="footline" id="read${i}"></div></section>`).join("")}</div>
 <div id="cutNote" class="note"></div><details id="slices" class="card pad"><summary>Ver todos os cortes ocultos desta amostra</summary><div id="sliceScores"></div></details><div id="summary"></div>`;
  const controls3d = createVolume($("#mesh"), (i) => choose(i));
  let view,
    truth,
    frame,
    missing = [],
    focus = -1,
    heat = false,
    show = true,
    cut = 0,
    x = 64,
    request = 0,
    mode = "manual",
    id,
    loading = false;
  const method = () => $("#method").value;
  const layerColor = (i) => palette[mode !== "manual" && i === 1 ? 4 : i];
  const stop = () => ticket !== seq;
  dispose = () => {
    ++request;
    controls3d.dispose();
  };
  function choose(i) {
    if (loading || !view || (heat && show)) return;
    focus = focus === i ? -1 : i;
    render();
  }
  function render() {
    if (!view || loading) return;
    const m = method();
    const spread = Number($("#spread").value) / 100;
    $("#spreadLabel").textContent = Math.round(spread * 100) + "%";
    $("#cutLabel").textContent = `${cut + 1} de ${view.cuts}`;
    $("#layers").innerHTML =
      heat && show
        ? `<span>${dot("#218e99")}0 px</span><span>${dot("#ffe27f")}3 px</span><span>${dot("#fe6143")}≥ 7 px</span><span>Erro de espessura</span>`
        : view.layers
            .map(
              (s, i) =>
                `<button class="${i === focus ? "active" : ""}" aria-pressed="${i === focus}">${dot(layerColor(i))}${s}</button>`,
            )
            .join("");
    $$("#layers button").forEach((b, i) => (b.onclick = () => choose(i)));
    controls3d.set(view[m], {
      cut,
      focus,
      spread,
      heat: heat && show,
      errors: view["error_" + m],
      auto: mode !== "manual",
    });
    draw();
  }
  function cutTable() {
    $("#slices").hidden = !show;
    if (!show) {
      $("#sliceScores").innerHTML = "";
      return;
    }
    const rows = view.hidden.map((j, index) => {
      const lin = cutScore("linear", j),
        spl = cutScore("spline", j);
      return [
        `<button class="link" data-index="${index}">Corte ${j + 1}</button>`,
        fmt(lin, 3),
        fmt(spl, 3),
        fmt(lin - spl, 3),
        fmt(cutScore("readers", j), 3),
      ];
    });
    $("#sliceScores").innerHTML =
      table(
        [
          "Corte",
          "MAE linear",
          "MAE spline",
          "Ganho da spline",
          "Diferença entre leitores",
        ],
        rows,
      ) +
      "<p class='caption'>Valores em pixels para a origem de âncoras selecionada. Um ganho positivo favorece a spline. A diferença absoluta média entre pares de leitores descreve a variação da referência. Ela não é um intervalo preditivo.</p>";
    for (const button of $$("#sliceScores button"))
      button.onclick = () => {
        const input = $("#cut");
        input.value = button.dataset.index;
        input.oninput({ target: input });
        $("#cutPanels").scrollIntoView({ block: "center" });
      };
  }
  function cutScore(m, j) {
    const values =
      m === "readers" ? view.disagreement[j] : view["error_" + m][j];
    const weights = values.map(() => view.count * 4);
    for (const [i, column] of missing) if (j === i) --weights[column >> 2];
    return (
      values.reduce((sum, err, k) => sum + err * weights[k], 0) /
      weights.reduce((a, b) => a + b, 0)
    );
  }
  function draw() {
    if (!view || loading) return;
    const m = method(),
      ref = truth.map((r) => r[cut]),
      pred = view[m].map((r) => r[cut]),
      err = view["error_" + m][cut];
    const all = (show ? [...ref, ...pred] : pred)
      .flat()
      .filter(Number.isFinite);
    const lo = Math.min(...all),
      hi = Math.max(...all),
      h = Math.max(176, hi - lo + 46),
      y0 = (hi + lo - h) / 2;
    const X = (j) => 3 + 6 * j,
      Y = (y) => (336 * (y - y0)) / h;
    const band = `x ${4 * x + 1}–${4 * x + 4}`;
    const thickness = (rows) => rows.at(-1)[x] - rows[0][x];
    const names = [
      frame ? "OCT + CONSENSO" : "CONSENSO",
      m === "spline" ? "SPLINE" : "LINEAR",
      "ESPESSURA",
    ];
    for (let i = 0; i < 3; i++) {
      const c = $("#graph" + i).getContext("2d");
      c.fillStyle = i === 2 ? "#edf4f6" : "#081e2e";
      c.fillRect(0, 0, 768, 336);
      $("#tag" + i).textContent = names[i];
      const read = $("#read" + i);
      if (!show && i !== 1) {
        c.fillStyle = i === 2 ? "#476274" : "#acc1cc";
        c.font = "500 23px Inter";
        c.textAlign = "center";
        c.fillText("Referência oculta", 384, 172);
        c.textAlign = "left";
        read.textContent = "Revele após inspecionar a previsão";
        continue;
      }
      if (i === 2) {
        const top = Math.max(3, Math.ceil(Math.max(...err)));
        for (let j = 0; j <= 3; j++) {
          let y = 296 - j * 88;
          c.strokeStyle = "#c7d9df";
          c.lineWidth = 1;
          c.beginPath();
          c.moveTo(0, y);
          c.lineTo(768, y);
          c.stroke();
          c.fillStyle = "#456372";
          c.font = "500 19px Inter";
          c.fillText(fmt((top * j) / 3, 1), 8, y - 6);
        }
        err.forEach((v, j) => {
          if (Number.isFinite(v)) {
            c.fillStyle = v >= 7 ? "#d34b3e" : v >= 3 ? "#cc771d" : "#159a95";
            c.fillRect(j * 6, 296 - (264 * v) / top, 5.8, (264 * v) / top);
          }
        });
        c.fillStyle = "#456372";
        c.font = "500 19px Inter";
        c.fillText("1", 7, 324);
        c.fillText("512 px", 696, 324);
      } else {
        const rows = i === 0 ? ref : pred;
        if (!i && frame) c.drawImage(frame, 0, y0, 512, h, 0, 0, 768, 336);
        for (let k = 0; k < rows.length; k++) {
          c.globalAlpha = focus === -1 || focus === k ? 1 : 0.23;
          c.beginPath();
          rows[k].forEach((v, j) => c.lineTo(X(j), Y(v)));
          c.strokeStyle = layerColor(k);
          c.lineWidth = 2.8;
          c.stroke();
          if (k + 1 < rows.length && (i || !frame)) {
            for (let j = 127; j >= 0; j--) c.lineTo(X(j), Y(rows[k + 1][j]));
            c.fillStyle = layerColor(k) + "40";
            c.fill();
          }
        }
        c.globalAlpha = 1;
      }
      if (i !== 1)
        for (const [row, column] of missing) {
          if (row !== cut) continue;
          c.fillStyle = "#f05159";
          c.fillRect(1.5 * column, 0, 2.5, 336);
        }
      c.strokeStyle = i === 2 ? "#184755" : "#fff3bc";
      c.lineWidth = 2;
      c.setLineDash([6, 5]);
      c.beginPath();
      c.moveTo(X(x), 0);
      c.lineTo(X(x), 336);
      c.stroke();
      c.setLineDash([]);
      read.innerHTML = `<span>${band}</span><strong>${fmt(i === 2 ? err[x] : thickness(i ? pred : ref))} px</strong>`;
    }
    const mae = cutScore(m, cut),
      baseline = cutScore("linear", cut);
    const gap = missing.find(([row]) => row === cut);
    const warning =
      gap && show
        ? " Coluna " + (gap[1] + 1) + " sem consenso, excluída da referência."
        : "";
    $("#cutNote").innerHTML =
      ico("scan-line") +
      `<div>${id === "avg" ? "Média sem alinhamento de 12 volumes. " : ""}${show ? `<b>Erro médio no corte ${cut + 1} · ${fmt(mae)} px</b> com ${m === "spline" ? "spline" : "interpolação linear"}. ${m === "spline" ? `A referência linear marcou ${fmt(baseline)} px. ` : ""}` : "O erro será exibido quando a referência for revelada. "}${show ? "Diferença entre leitores no bloco selecionado · " + fmt(view.disagreement[cut][x]) + " px. " : ""}A espessura vai da ILM à OBRPE. Cada ponto resume quatro colunas da grade de 512 px. Calculamos o erro antes de tirar a média. A separação 3D é ilustrativa.${warning}</div>`;
  }
  function loadImage() {
    frame = null;
    if (!show || id === "avg" || !state.images) return;
    const current = request,
      at = cut,
      img = new Image();
    img.onload = () => {
      if (!stop() && request === current && at === cut && show) {
        frame = img;
        draw();
      }
    };
    img.onerror = () => {
      if (!stop() && current === request && at === cut)
        toast("Imagem indisponível. Exibindo o consenso manual.");
    };
    img.src = `/v3/scan/${id}/${cut}.png`;
  }
  async function change() {
    const stamp = ++request;
    id = $("#volume").value;
    const individual = id !== "avg" && state.images;
    if (!individual) $("#origin").value = "manual";
    $("#origin").disabled = !individual;
    mode = $("#origin").value;
    loading = true;
    $("#mesh").classList.add("pending");
    $("#cutPanels").style.visibility = "hidden";
    $("#cut").disabled = true;
    $("#cutLabel").textContent = "Carregando…";
    $("#cutNote").textContent = "Conferindo os dados…";
    $("#summary").innerHTML = "";
    $("#slices").hidden = true;
    $("#actions").innerHTML = actions(mode === "manual" ? "oct" : "oct_auto");
    sync();
    try {
      const [ref, estimated] = await Promise.all([
        id === "avg" ? d.view : api(`volume/${id}/manual`),
        mode === "manual" ? null : api(`volume/${id}/${mode}`),
      ]);
      if (stop() || stamp !== request) return;
      loading = false;
      view = estimated || ref;
      view.disagreement = ref.disagreement;
      missing = ref.missing || [];
      truth = estimated ? [ref.observed[0], ref.observed.at(-1)] : ref.observed;
      focus = -1;
      const r = $("#cut");
      r.max = view.hidden.length - 1;
      r.value = Math.floor(view.hidden.length / 2);
      r.disabled = false;
      cut = view.hidden[+r.value];
      $("#mesh").classList.remove("pending");
      $("#cutPanels").style.visibility = "visible";
      $("#guide").textContent =
        mode === "paired"
          ? "Ajuste exploratório após inspecionar os erros. Falta uma nova amostra para testá-lo."
          : id === "avg"
            ? "Média de 12 volumes de 19 cortes, sem registro foveal. Selecione uma camada para isolá-la."
            : "Arraste para girar e selecione uma fronteira para isolá-la. A profundidade indica a ordem dos cortes.";
      loadImage();
      render();
      summarize();
      cutTable();
    } catch (err) {
      if (!stop() && stamp === request) {
        $("#cutNote").textContent = err.message;
        $("#cutLabel").textContent = "Indisponível";
        toast(err.message);
      }
    }
  }
  function summarize() {
    const m = method(),
      f = d.metrics[m],
      gain = d.gain;
    const rows = [
      ["Manual", d.metrics],
      ["Automática · inicial", a.metrics],
      ["Automática · exploratória", a.exploratory.metrics],
    ];
    $("#summary").innerHTML =
      section("Avaliação dos 20 volumes", chip("F2 · Reanálise")) +
      stats([
        [
          "Erro com âncoras manuais",
          fmt(f.mae, 3),
          "px",
          m === "spline" ? "Spline cúbica" : "Interpolação linear",
        ],
        [
          "Ganho da spline",
          fmt(gain.mean, 3),
          "px",
          `IC 95% de ${interval([gain.low, gain.high])}`,
        ],
        [
          "Erro automático inicial",
          fmt(a.metrics[m].mae, 3),
          "px",
          "Duas fronteiras externas",
        ],
        [
          "Discordância manual",
          fmt(d.disagreement, 3),
          "px",
          "Entre pares de avaliadores",
        ],
      ]) +
      note(
        "A spline reduziu o erro médio de espessura, mas aumentou o erro médio de posição nas cinco fronteiras. Deslocamentos na mesma direção podem se cancelar na subtração. O intervalo do ganho considera volumes independentes e previsões fixas.",
      ) +
      `<div class="pair">${card(
        "Erro médio de espessura em px",
        table(
          ["Âncoras", "Linear", "Spline"],
          rows.map(([s, v]) => [s, fmt(v.linear.mae, 3), fmt(v.spline.mae, 3)]),
        ) +
          `<p class="caption">Nas âncoras, o erro inicial da segmentação foi de ${fmt(a.metrics.anchors.mae)} px. A revisão exploratória usou os erros conhecidos. A primeira versão continua como comparação automática principal.</p>`,
      )}
  ${card(
    "Erro de localização em px",
    table(
      ["Fronteira", "Linear", "Spline", "P95 linear", "P95 spline"],
      d.view.layers.map((s, i) => [
        s,
        fmt(d.metrics.linear.border_mae[i], 3),
        fmt(d.metrics.spline.border_mae[i], 3),
        fmt(d.metrics.linear.border_p95[i]),
        fmt(d.metrics.spline.border_p95[i]),
      ]),
    ),
  )}</div>` +
      limits(
        [
          ...d.limits.slice(0, 3),
          "A análise usa 275 cortes de apoio e 255 ocultos em cinco divisões. Uma coluna oculta sem consenso foi excluída. O visor resume os pontos válidos em blocos.",
        ],
        src("OCT", "Método e fontes") +
          " · " +
          link("https://doi.org/10.5522/04/22128671.v4", "OCT5k") +
          " · " +
          link("https://doi.org/10.1109/TMI.2017.2780115", "Rasti et al."),
      );
  }
  $("#volume").onchange = $("#origin").onchange = change;
  $("#spread").oninput = render;
  $("#method").onchange = () => {
    render();
    if (!loading) summarize();
  };
  $("#cut").oninput = (e) => {
    cut = view.hidden[+e.target.value];
    loadImage();
    render();
  };
  $("#reveal").onclick = (e) => {
    show = !show;
    e.currentTarget.textContent = show
      ? "Ocultar referência"
      : "Revelar referência";
    if (!loading) {
      focus = -1;
      cutTable();
      loadImage();
      render();
    }
  };
  toggle("display", (i) => {
    heat = !!i;
    focus = -1;
    render();
  });
  $("#out").onclick = () => controls3d.resize(0.85);
  $("#in").onclick = () => controls3d.resize(1.18);
  $("#reset").onclick = () => {
    focus = -1;
    controls3d.reset();
    render();
  };
  for (const canvas of $$("#cutPanels canvas")) {
    canvas.onpointerdown = canvas.onpointermove = (e) => {
      const b = canvas.getBoundingClientRect();
      x = Math.max(
        0,
        Math.min(127, Math.floor(((e.clientX - b.left) * 128) / b.width)),
      );
      draw();
    };
    canvas.onkeydown = (e) => {
      if (["ArrowLeft", "ArrowRight"].includes(e.key)) {
        e.preventDefault();
        x = Math.min(127, Math.max(0, x + (e.key === "ArrowLeft" ? -1 : 1)));
        draw();
      }
    };
  }
  return change();
}
function validation(d) {
  main.innerHTML =
    top(
      null,
      "Validação e reprodução",
      "Cada recálculo compara o resultado integral ao hash da edição. Os dados individuais ficam fora do pacote.",
    ) +
    `<div class="jobs">${Object.entries(names)
      .map(
        ([key, name]) =>
          `<section class="card pad job"><div class="cardtop"><h3>${name}</h3>${key === "progression" ? chip("F1 · Sintético", "ochre") : chip("F2 · Reanálise")}</div><code>SHA-256 · ${d.reports[key]}</code><div data-job="${key}"></div>${actions(key)}</section>`,
      )
      .join("")}</div>` +
    note(
      "O recálculo confirma a reprodução numérica desta edição. A validação externa exige uma fonte independente com previsões congeladas antes da abertura. O agente de campanhas não tem acesso ao avaliador pela interface.",
    ) +
    card(
      "Critérios de liberação",
      table(
        ["Nível", "Evidência mínima", "Nesta edição"],
        [
          ["F1 · Sintético", "Teste numérico", "Progressão"],
          [
            "F2 · Reanálise",
            "Reprodução de dados publicados",
            "Seis relatórios",
          ],
          [
            "F3 · Calibrado internamente",
            "Grupos reservados e critérios aprovados",
            "Nenhum",
          ],
          [
            "F4 · Validação externa",
            "Fonte independente e dois pareceres",
            "Nenhum",
          ],
        ],
      ) +
        `<p>${src("VALIDACAO", "Procedimento de avaliação")} · ${src("CATALOGO", "Catálogo de dados")} · ${src("AUDITORIA", "Auditoria científica")} · <a class="link" href="/v3/manifest" download="matrix-release.json">Baixar manifesto</a></p>`,
    );
}
function renderOrigins({ campaigns }) {
  main.innerHTML = top(
    null,
    tabs.origens,
    "Pesquisa computacional · Sem uso clínico. As hipóteses causais permanecem abertas.",
  );
  const element = (tag, text = "", classes = "") => {
    const node = document.createElement(tag);
    node.textContent = text;
    node.className = classes;
    return node;
  };
  const guide = element(
    "p",
    "F2 identifica reanálises retrospectivas. Literatura identifica resultados de estudos publicados. F1 identifica testes sintéticos limitados às premissas do modelo.",
    "note",
  );
  const section = element("section");
  section.setAttribute("aria-labelledby", "origins-title");
  const heading = element("h2", "Campanhas de investigação", "sectionhead");
  heading.id = "origins-title";
  const grid = element("div", "", "origins-grid");
  for (const campaign of campaigns) {
    const article = element("article", "", "card pad");
    const title = element("h3", campaign.pergunta);
    const identifiers = element("small", `${campaign.id} · ${campaign.qid}`);
    const hypotheses = element("ol");
    for (const hypothesis of campaign.hipoteses) {
      hypotheses.append(element("li", hypothesis));
    }
    const evidence = element("dl");
    for (const [label, value] of [
      ["Nível de evidência", campaign.nivel],
      ["Evidência a favor", campaign.favor],
      ["Evidência contrária", campaign.contra],
      ["O que falta", campaign.falta],
      ["Resultado", campaign.resultado],
      ["Próxima observação", campaign.proxima],
    ]) {
      evidence.append(element("dt", label), element("dd", value));
    }
    article.append(
      identifiers,
      title,
      element("h4", "Hipóteses concorrentes"),
      hypotheses,
      evidence,
    );
    const sources = element("p", "", "origins-sources");
    for (const pmid of campaign.pmids) {
      if (typeof pmid !== "string" || !/^[0-9]+$/.test(pmid)) continue;
      const source = element("a", `PMID ${pmid}`, "link");
      source.href = `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`;
      sources.append(source);
    }
    if (sources.childElementCount) article.append(sources);
    grid.append(article);
  }
  section.append(heading, grid);
  main.append(guide, section);
}

async function navigate() {
  const ticket = ++seq;
  dispose?.();
  dispose = null;
  const name = location.hash.slice(1) || "anatomia";
  if (!Object.hasOwn(tabs, name)) {
    location.replace("/v2" + location.hash);
    return;
  }
  const version = name === "cientista" || name === "origens" ? "4.0" : "3.0";
  $(".lab b").textContent = version;
  $(".edition").textContent = "Retina Lab · Matrix " + version;
  document.title = `Matrix ${version} · Retina Lab`;
  $("#topnav").innerHTML = Object.entries(tabs)
    .map(
      ([k, v]) =>
        `<a href="#${k}" ${k === name ? 'class="current" aria-current="page"' : ""}>${v}</a>`,
    )
    .join("");
  const nav = $("#topnav"),
    active = $("#topnav .current");
  nav.scrollLeft = active.offsetLeft - nav.offsetLeft - nav.clientWidth / 2;
  main.innerHTML = '<div class="waiting">Verificando os dados da edição…</div>';
  window.scrollTo(0, 0);
  try {
    if (name === "origens") {
      const origins = await api("origins", false, 4);
      if (ticket === seq) renderOrigins(origins);
      return;
    }
    state = await api("status");
    if (ticket !== seq) return;
    if (name === "anatomia") {
      const data = await Promise.all([
        api("report/oct"),
        api("report/oct_auto"),
      ]);
      if (ticket !== seq) return;
      await anatomy(...data, ticket);
    } else if (name === "cientista") {
      const studies = await api("studies", false, 4);
      if (ticket !== seq) return;
      main.innerHTML = top(
        null,
        tabs.cientista,
        "Pesquisa computacional · Sem uso clínico<br>Evidência F1 sintética. A validação biológica exige dados independentes.",
      );
      $("#actions").innerHTML =
        `<div class="actions">${src("CIENTISTA_V4", "Guia de auditoria")}
         <a class="btn" href="/v4/studies" download="matrix-estudos.json">${ico("download")} Exportar resumos</a></div>`;
      renderStudies(main, studies);
    } else {
      const pages = {
        rho: ["rho", rho],
        energia: ["energy", energy],
        funcao: ["erg", erg],
        tecidos: ["tissue", tissue],
        progressao: ["progression", progression],
        validacao: [null, validation],
      };
      const [key, fn] = pages[name],
        d = await api(key ? "report/" + key : "manifest");
      if (ticket !== seq) return;
      fn(d);
    }
    sync();
  } catch (e) {
    if (ticket === seq) {
      main.innerHTML =
        '<div class="waiting">Não foi possível conferir esta edição. <button class="link">Tentar novamente</button></div>';
      $(".waiting button").onclick = navigate;
      console.error(e);
    }
  }
}
window.addEventListener("hashchange", navigate);
navigate();
function graph(series, xlabel, ylabel, scatter = false) {
  const xs = series.flatMap((s) => s.x),
    ys = series.flatMap((s) => s.y);
  const a = Math.min(...xs, ...(scatter ? ys : [])),
    b = Math.max(...xs, ...(scatter ? ys : []));
  const bottom = scatter ? a : Math.min(...ys) - 0.012,
    upper = scatter ? b : Math.max(...ys) + 0.012;
  const X = (x) => 62 + (462 * (x - a)) / (b - a),
    Y = (y) => 269 - (215 * (y - bottom)) / (upper - bottom);
  let grid = "";
  for (let i = 0; i < 5; i++) {
    const y = bottom + (i * (upper - bottom)) / 4,
      x = a + (i * (b - a)) / 4;
    grid += `<path stroke="#dce5e9" d="M62 ${Y(y)}H524"/><text x="52" text-anchor="end" y="${Y(y) + 4}">${fmt(y)}</text><text x="${X(x)}" text-anchor="middle" y="292">${fmt(x, scatter ? 2 : 1)}</text>`;
  }
  return `<svg class="graph" viewBox="0 0 560 330" role="img" aria-label="${ylabel} por ${xlabel}"><text x="12" y="25">${ylabel}</text><text x="298" y="322" text-anchor="middle">${xlabel}</text>${grid}
 ${scatter ? '<path stroke="#90a5b0" stroke-dasharray="7 5" stroke-width="2" d="M62 269L524 54"/>' : ""}
 ${series.map((s) => `${scatter ? "" : `<polyline points="${s.x.map((x, j) => X(x) + "," + Y(s.y[j])).join(" ")}" fill="none" stroke="${s.color}" stroke-width="2.5" stroke-dasharray="${s.dash || ""}"/>`}${s.x.map((x, j) => `<circle cx="${X(x)}" cy="${Y(s.y[j])}" r="${scatter ? 4.7 : 2.6}" fill="${s.color}" opacity=".79"><title>${s.titles?.[j] || s.label} · ${fmt(x)} / ${fmt(s.y[j], 4)}</title></circle>`).join("")}`).join("")}</svg><div class="legend">${series.map((s) => `<span>${dot(s.color)}${s.label}</span>`).join("")}</div>`;
}
function rho(d) {
  const tr = d.panels.find(
      (p) => p.name === "Transporte" && p.setup === "dois_basais",
    ),
    points = d.transfer_points;
  const [m0, b, a] = tr.models;
  main.innerHTML =
    top(
      "rho",
      "Transferência da rodopsina",
      "F2 · Expressão de superfície em células HEK293T. Transferência retrospectiva de McKee para Roushar.",
    ) +
    stats([
      [
        "Trocas em teste",
        tr.n,
        "variantes",
        tr.positions + " posições fora do treino",
      ],
      ["Erro de B", fmt(b.mae, 4), "log₂", "Basais MEE e veículo"],
      ["Erro de A", fmt(a.mae, 4), "log₂", "Com resposta a YC-001"],
      [
        "Ganho B − A",
        fmt(tr.gain, 4),
        "log₂",
        "IC 95% de " + interval(tr.ci95),
      ],
    ]) +
    note(d.summary) +
    `<div class="pair"><div class="card pad"><div class="cardtop"><h3>Resposta média por posição</h3>${segments("models", ["B", "A", "M0"])}</div><div id="points"></div><p class="caption">A diagonal indica coincidência. Cada ponto mostra a média entre trocas da mesma posição. O erro é calculado por troca antes da média por posição.</p></div>
 ${card(
   "Teste de transferência",
   `<p>${d.unit} · Intensidade relativa</p>${table(
     ["Modelo", "MAE", "IC 95%", "Spearman"],
     tr.models.map((m) => [
       m.name,
       fmt(m.mae, 3),
       interval(m.ci95),
       fmt(m.spearman, 3),
     ]),
   )}<p>M0 usa a média do treino. B usa os basais e A inclui a resposta adicional.</p><p>O alvo ficou abaixo de zero em ${d.shift.train_negative} de ${d.shift.train_n} trocas no treino e em apenas ${d.shift.test_negative} de ${d.shift.test_n} no teste.</p><p>Ao refazer os ajustes, o intervalo do ganho foi de ${interval([tr.refit[0], tr.refit[2]], 4)}.</p>`,
 )}</div>` +
    card(
      "Intervalos de previsão de 90% em ajuste separado",
      table(
        ["Modelo", "Posições cobertas", "Cobertura", "IC 95%", "Largura log₂"],
        d.intervals.map((v) => [
          v.name,
          v.covered + " / " + v.positions,
          fmt(v.coverage * 100, 1) + "%",
          interval(
            v.ci95.map((v) => v * 100),
            1,
          ) + "%",
          fmt(v.width, 3),
        ]),
      ) +
        "<p>Uma posição conta como coberta se todas as trocas da posição estiverem dentro do intervalo. Maior largura pode facilitar essa cobertura.</p>",
    ) +
    card(
      "Todos os recortes",
      table(
        [
          "Painel",
          "Basais",
          "Trocas",
          "Posições",
          "MAE M0",
          "MAE B",
          "MAE A",
          "Ganho",
          "IC 95%",
        ],
        d.panels.map((p) => [
          p.name.replace("_", " · "),
          p.setup === "dois_basais" ? "MEE e veículo" : "MEE",
          p.n,
          p.positions,
          ...p.models.map((m) => fmt(m.mae, 3)),
          fmt(p.gain, 3),
          interval(p.ci95),
        ]),
      ) +
        '<p class="caption">O painel de temperatura usa um desfecho distinto. Somente o recorte de transporte compara os dois estudos.</p>',
    ) +
    limits(d.limitations, src("RHO", "Protocolo de RHO e fontes"));
  const draw = (i) => {
    const model = [b, a, m0][i].name;
    $("#points").innerHTML = graph(
      [
        {
          label: "Modelo " + model,
          x: points.map((p) => p.observed),
          y: points.map((p) => p[model]),
          titles: points.map((p) => "Posição " + p.position),
          color: "#008578",
        },
      ],
      "Observado em log₂",
      "Previsto em log₂",
      true,
    );
  };
  toggle("models", draw);
  draw(0);
}
function energy(d) {
  const r = d.supplement.recovery;
  main.innerHTML =
    top(
      "energy",
      "Dinâmica metabólica",
      "F2 · Fluorescência do sensor ATeam1.03 em bastonetes de camundongo. Médias digitalizadas.",
    ) +
    `<div class="grid"><div class="card pad"><div class="cardtop"><h3>Transferência de WT para P23H/+</h3>${segments(
      "conditions",
      d.curves.map((c) => c.condition),
    )}</div>
 <div id="curves"></div><label><span class="rangeSteps">Tempo após o início <b id="time"></b></span><input id="timeRange" type="range" min="0" value="10"></label></div>
 <div class="card pad"><h3>Leitura no instante selecionado</h3><div id="sample"></div><p>A curva laranja aplica o ajuste de WT ao basal de P23H/+. A referência azul desloca a média de WT para o mesmo basal.</p><p class="caption">Tempo de vida maior indica queda de ATP. Faltam os dados por animal para calcular a incerteza entre indivíduos.</p></div></div>` +
    section(
      "Erro médio após a troca de solução",
      chip("Médias de grupos", "gray"),
    ) +
    card(
      "Comparação em nanossegundos",
      table(
        [
          "Condição",
          "Ajuste",
          "Basal constante",
          "WT sem ajuste",
          "WT alinhado",
        ],
        d.curves.map((c) => [
          c.condition,
          fmt(c.mae_ns, 5),
          fmt(c.persistence_mae_ns, 5),
          fmt(c.wt_mae_ns, 5),
          fmt(c.aligned_wt_mae_ns, 5),
        ]),
      ) +
        "<p>O ajuste melhora em relação ao basal constante. A diferença para o WT alinhado é pequena e muda de direção entre condições.</p>",
    ) +
    card(
      "Recuperação no suplemento",
      `<p>Após o retorno da solução em ${fmt(r.return_min, 1)} min, a média do sinal atingiu metade da recuperação em <b>${fmt(r.half_recovery_min)} min</b>. O painel ${r.panel} reúne ${r.slices} cortes de ${r.animals} animais.</p>`,
    ) +
    limits(
      d.limitations,
      src("ENERGIA", "Método de extração") +
        " · " +
        link("https://doi.org/" + d.doi, "Wögenstein et al."),
    );
  function draw(i) {
    const c = d.curves[i],
      range = $("#timeRange");
    const series = [
      ["P23H/+ observado", "observed_ns", "#008474"],
      ["Previsão", "predicted_ns", "#cb6520", "7 3"],
      ["WT alinhado", "aligned_wt_ns", "#476fce", "3 5"],
      ["Basal", "control_ns", "#738797", "4 3"],
    ].map(([label, key, color, dash]) => ({
      label,
      color,
      dash,
      x: c.time_min,
      y: c[key],
    }));
    $("#curves").innerHTML = graph(
      series,
      "Tempo em minutos",
      "Tempo de vida em ns",
    );
    range.max = c.time_min.length - 1;
    range.oninput = () => {
      let j = +range.value;
      $("#time").textContent = fmt(c.time_min[j]) + " min";
      $("#sample").innerHTML = table(
        ["Sinal", "ns"],
        series
          .map((s) => [dot(s.color) + " " + s.label, fmt(s.y[j], 5)])
          .concat([
            [
              "Erro absoluto",
              fmt(Math.abs(c.predicted_ns[j] - c.observed_ns[j]), 5),
            ],
          ]),
      );
      $$("#curves circle").forEach((el, k) =>
        el.setAttribute("r", k % c.time_min.length === j ? 5 : 2.5),
      );
    };
    range.oninput();
  }
  toggle("conditions", draw);
  draw(0);
}
function erg(d) {
  main.innerHTML =
    top("erg", "Eletrorretinograma", "F2 · " + d.summary) +
    stats([
      [
        "Marcações da onda a",
        d.markers,
        "marcas",
        d.steps + " etapas de estímulo",
      ],
      ["Erro de amplitude", fmt(d.mae_uv), "µV", "Média absoluta"],
      [
        "Erro temporal",
        fmt(d.mae_ms, 3),
        "ms",
        "P95 de " + fmt(d.p95_ms, 3) + " ms",
      ],
      ["Resolução temporal", fmt(d.dt_ms, 1), "ms", "Intervalo entre amostras"],
    ]) +
    note(
      "Um arquivo animal com dois canais. O resultado testa a leitura do sinal. Falta uma coorte independente e registro espacial para localizar função na retina 3D.",
    ) +
    card(
      "Repetições nos mesmos canais",
      table(
        ["Referência", "MAE em µV"],
        [
          ["Primeira repetição", fmt(d.repeat_mae_uv.first, 3)],
          ["Média anterior", fmt(d.repeat_mae_uv.mean, 3)],
          ["Zero", fmt(d.repeat_mae_uv.zero, 3)],
        ],
      ) +
        `<p>Em ${d.repeats} repetições, a referência constante em zero teve o menor erro. O ensaio usa o mínimo entre 5 e 40 ms após o estímulo.</p>`,
    ) +
    limits(
      d.limitations,
      src("ERG", "Método e arquivo de exemplo") +
        " · " +
        link(d.source, "ERGAssist"),
    );
}
function tissue(d) {
  main.innerHTML =
    top(
      "tissue",
      "Tecidos e organoides",
      "F2 · Estabilidade de contrastes de RNA em tecido humano e organoides retinianos.",
    ) +
    card(
      "IDUA no epitélio pigmentar",
      table(
        [
          "Mínimo de núcleos",
          "Pseudocontagem",
          "Pares",
          "Bilateral",
          "Log₂ pareado",
          "Omissões positivas",
          "Negativas",
        ],
        d.idua.map((v) => [
          v.minimum_nuclei,
          fmt(v.pseudocount, 1),
          v.pairs,
          v.bilateral,
          fmt(v.paired_log2, 3),
          v.omission_positive,
          v.omission_negative,
        ]),
      ) +
        "<p>Contraste entre mácula e região temporal. As omissões repetem a análise retirando um doador por vez quando ainda há pares suficientes.</p>",
    ) +
    note(d.summary) +
    card(
      "Sensibilidade à retirada de organoides",
      table(
        [
          "Estudo",
          "Estágio",
          "Grupo",
          "Gene",
          "Seleção",
          "Log₂",
          "Faixa após omissão",
        ],
        d.omissions.map((o) => [
          o.study,
          o.stage,
          o.group,
          o.gene,
          o.annotation,
          fmt(o.log2_ratio, 3),
          interval([o.low, o.high]),
        ]),
      ) +
        '<p class="caption">Os extremos descrevem sensibilidade à retirada de uma unidade. Não estimam um intervalo de confiança.</p>',
    ) +
    card(
      "Glia putativa por estágio",
      table(
        ["Estudo", "Estágio", "Gene", "Seleção", "Células nos grupos", "Log₂"],
        d.glia.map((v) => [
          v.study,
          v.stage,
          v.gene,
          v.annotation,
          v.cells.join(" / "),
          v.eligible ? fmt(v.log2_ratio, 3) : "Insuficiente",
        ]),
      ),
    ) +
    limits(d.limitations, src("TECIDO", "Critérios, dados e análises"));
}
function progression(d) {
  main.innerHTML =
    top("progression", "Progressão em USH2A", "F1 · " + d.summary) +
    stats([
      ["Participantes reais", d.clinical_n, "", "Acesso pendente"],
      ["Registros artificiais", d.primary.n, "completos", "Teste de software"],
      [
        "Divisões",
        d.primary.folds.length,
        "grupos",
        d.primary.folds.join(" / "),
      ],
      ["Horizonte", 48, "meses", "Grade simulada"],
    ]) +
    note(
      "Avaliação clínica bloqueada. O protocolo RUSH2A requer acesso autorizado, revisão ética e conferência da grade de pontos. A Matrix não gera prognóstico individual.",
    ) +
    limits(d.limitations, src("PROGRESSAO", "Critérios para dados reais"));
}
