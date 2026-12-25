// O texto de cada estudo é local e livre. Nunca interpretá-lo como HTML.
function element(tag, text = "", classes = "") {
  const node = document.createElement(tag);
  node.className = classes;
  node.textContent = text;
  return node;
}

const verdicts = {
  CORROBORADO_IN_SILICO: "Corroborada in silico",
  INCONCLUSIVO: "Inconclusiva",
  REFUTADO: "Refutada",
  BLOQUEADO_POR_DADOS: "Bloqueada por dados",
};
const stages = {
  PREREGISTERED: "Pré-registrado",
  BLINDED: "Medições cegadas",
  QC_FAILED: "Reprovado no controle de qualidade",
  EVALUATED: "Avaliado",
};
const models = {
  rho: "Rodopsina",
  energy: "Energia",
  tissue: "Tecido",
  progression: "Progressão",
};

const number = (x) =>
  x.toLocaleString("pt-BR", {
    maximumSignificantDigits: 4,
    notation: x !== 0 && Math.abs(x) < 1e-4 ? "scientific" : "standard",
  });

// Escala independente por desfecho. As faixas de sensibilidade não são ICs.
function uncertainty({ effect, unit, ci, sensitivity }, threshold) {
  const plot = element("figure", "", "uncertainty");
  const rows = [
    ["IC 95%", ci],
    ["Ruído", sensitivity?.noise],
    ["Perdas", sensitivity?.missing],
    ["Lotes", sensitivity?.batch],
  ].filter(([, span]) => span);
  const points = [0, threshold, effect, ...rows.flatMap(([, span]) => span)];
  const left = Math.min(...points);
  const width = Math.max(...points) - left;
  const x = (v) => `${4 + (92 * (v - left)) / width}%`;

  plot.append(
    element("figcaption", `Diferença de ${number(effect)} ${unit}`),
    element("small", "Intervenção menos controle negativo"),
  );
  const ranges = element("div", "", "study-ranges");
  ranges.style.setProperty("--null", x(0));
  ranges.style.setProperty("--target", x(threshold));
  for (const [name, [lo, hi]] of rows) {
    const row = element("div");
    const track = element("span", "", "study-track");
    track.setAttribute("aria-hidden", "true");
    const band = element("i");
    band.style.left = x(lo);
    band.style.right = `calc(100% - ${x(hi)})`;
    track.append(band);
    if (name === "IC 95%") {
      const point = element("b");
      point.style.left = x(effect);
      track.append(point);
    }
    row.append(
      element("span", name),
      track,
      element("span", `${number(lo)} a ${number(hi)}`),
    );
    ranges.append(row);
  }
  plot.append(
    ranges,
    element(
      "small",
      `Linha contínua em zero · Tracejado no limiar de ${number(threshold)} ${unit}`,
    ),
  );
  return plot;
}

function studyCard(study) {
  const { analysis, primary, status, cost, blinded } = study;
  const card = element("article", "", "card pad study");
  const head = element("div", "", "cardtop");
  head.append(
    element("h3", models[primary.model] ?? primary.model),
    element("span", verdicts[analysis?.verdict] ?? stages[status], "chip gray"),
  );
  const mask =
    status === "PREREGISTERED"
      ? "Cegamento previsto"
      : blinded
        ? "Grupos cegados"
        : "Grupos revelados";
  card.append(
    head,
    element("small", `${study.id} · ${study.evidence} · ${mask}`),
    element("p", study.hypothesis, "study-hypothesis"),
  );

  const threshold =
    primary.direction === "increase" ? primary.margin : -primary.margin;
  if (analysis?.ci && Number.isFinite(analysis.effect)) {
    card.append(uncertainty(analysis, threshold));
  }
  if (analysis) card.append(element("p", analysis.reason, "study-reason"));

  const audit = element("details");
  audit.append(
    element("summary", "Pré-registro e desenho experimental"),
    element("p", `${stages[status]} · ${study.domain}`),
    element(
      "p",
      `Desfecho em ${number(primary.time)} τ · Limiar de ${number(threshold)} u.a.`,
    ),
    element(
      "p",
      `${study.n_per_group} unidades biológicas por grupo · ${study.technical} réplicas técnicas por unidade · ${study.batches} lotes`,
    ),
    element(
      "p",
      `${cost.animals} animais · ${number(cost.credits)} créditos · ${number(cost.minutes)} min simulados`,
    ),
  );
  if (analysis?.baseline) {
    const { null_mae, model_mae } = analysis.baseline;
    audit.append(
      element(
        "p",
        `Erro absoluto médio ao omitir lotes · Contraste nulo ${number(null_mae)} ${analysis.unit} · Modelo ${number(model_mae)} ${analysis.unit}`,
      ),
    );
  }
  if (analysis?.n && Object.keys(analysis.n).length) {
    const observed = Object.entries(analysis.n)
      .map(([group, n]) => `${group} (${n})`)
      .join(" · ");
    audit.append(element("p", "Animais avaliáveis por grupo · " + observed));
  }
  audit.append(element("code", `SHA-256 · ${study.sha256}`));
  card.append(
    element("h4", "Próximo experimento real de bancada"),
    element("p", study.wet_assay),
    audit,
  );
  return card;
}

export function renderStudies(main, { published, local }) {
  const collections = [
    ["Estudos locais", local],
    ["Estudos desta edição", published],
  ];
  for (const [label, studies] of collections) {
    if (!studies.length) continue;
    const section = element("section");
    const header = element("div", "", "sectionhead");
    header.append(element("h2", label), element("small", "Somente leitura"));
    const grid = element("div", "", "study-grid");
    for (const study of studies) grid.append(studyCard(study));
    section.append(header, grid);
    main.append(section);
  }
  if (!local.length && !published.length) {
    main.append(element("p", "Nenhum pré-registro encontrado."));
  }
  main.append(
    element(
      "p",
      "Cada gráfico tem escala própria. O intervalo de confiança de 95% usa reamostragem de lotes e unidades biológicas. As outras faixas mostram a sensibilidade a ruído, perdas e retirada de lotes. F3 prospectivo externo e F4 clínico permanecem bloqueados.",
      "note",
    ),
  );
}
