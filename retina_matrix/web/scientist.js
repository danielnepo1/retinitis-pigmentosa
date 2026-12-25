// Each study contains local free text. Never interpret it as HTML.
function element(tag, text = "", classes = "") {
  const node = document.createElement(tag);
  node.className = classes;
  node.textContent = text;
  return node;
}

const verdicts = {
  CORROBORATED_IN_SILICO: "Corroborated in silico",
  INCONCLUSIVE: "Inconclusive",
  REFUTED: "Refuted",
  BLOCKED_BY_DATA: "Blocked by data",
  CORROBORADO_IN_SILICO: "Corroborated in silico",
  INCONCLUSIVO: "Inconclusive",
  REFUTADO: "Refuted",
  BLOQUEADO_POR_DADOS: "Blocked by data",
};
const stages = {
  PREREGISTERED: "Preregistered",
  BLINDED: "Blinded measurements",
  QC_FAILED: "Quality control failed",
  EVALUATED: "Evaluated",
};
const models = {
  rho: "Rhodopsin",
  energy: "Energy",
  tissue: "Tissue",
  progression: "Disease Progression",
};

const number = (x) =>
  x.toLocaleString("en-US", {
    maximumSignificantDigits: 4,
    notation: x !== 0 && Math.abs(x) < 1e-4 ? "scientific" : "standard",
  });

// Independent scales per outcome. Sensitivity ranges are not CIs.
function uncertainty({ effect, unit, ci, sensitivity }, threshold) {
  const plot = element("figure", "", "uncertainty");
  const rows = [
    ["95% CI", ci],
    ["Noise", sensitivity?.noise],
    ["Losses", sensitivity?.missing],
    ["Batches", sensitivity?.batch],
  ].filter(([, span]) => span);
  const points = [0, threshold, effect, ...rows.flatMap(([, span]) => span)];
  const left = Math.min(...points);
  const width = Math.max(...points) - left;
  const x = (v) => `${4 + (92 * (v - left)) / width}%`;

  plot.append(
    element("figcaption", `Difference of ${number(effect)} ${unit}`),
    element("small", "Intervention minus negative control"),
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
    if (name === "95% CI") {
      const point = element("b");
      point.style.left = x(effect);
      track.append(point);
    }
    row.append(
      element("span", name),
      track,
      element("span", `${number(lo)} to ${number(hi)}`),
    );
    ranges.append(row);
  }
  plot.append(
    ranges,
    element(
      "small",
      `Solid line at zero · Dashed line at threshold ${number(threshold)} ${unit}`,
    ),
  );
  return plot;
}

function studyCard(study) {
  const { primary, status, cost, blinded } = study;
  const analysis = study.analysis?.unit === "u.a."
    ? { ...study.analysis, unit: "a.u." }
    : study.analysis;
  const card = element("article", "", "card pad study");
  const head = element("div", "", "cardtop");
  head.append(
    element("h3", models[primary.model] ?? primary.model),
    element("span", verdicts[analysis?.verdict] ?? stages[status], "chip gray"),
  );
  const mask =
    status === "PREREGISTERED"
      ? "Planned blinding"
      : blinded
        ? "Blinded groups"
        : "Unblinded groups";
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
    element("summary", "Preregistration and experimental design"),
    element("p", `${stages[status]} · ${study.domain}`),
    element(
      "p",
      `Outcome at ${number(primary.time)} τ · Threshold of ${number(threshold)} a.u.`,
    ),
    element(
      "p",
      `${study.n_per_group} biological units per group · ${study.technical} technical replicates per unit · ${study.batches} batches`,
    ),
    element(
      "p",
      `${cost.animals} animals · ${number(cost.credits)} credits · ${number(cost.minutes)} simulated min`,
    ),
  );
  if (analysis?.baseline) {
    const { null_mae, model_mae } = analysis.baseline;
    audit.append(
      element(
        "p",
        `Mean absolute error when omitting batches · Null contrast ${number(null_mae)} ${analysis.unit} · Model ${number(model_mae)} ${analysis.unit}`,
      ),
    );
  }
  if (analysis?.n && Object.keys(analysis.n).length) {
    const observed = Object.entries(analysis.n)
      .map(([group, n]) => `${group} (${n})`)
      .join(" · ");
    audit.append(element("p", "Evaluable animals per group · " + observed));
  }
  audit.append(element("code", `SHA-256 · ${study.sha256}`));
  card.append(
    element("h4", "Next wet lab experiment"),
    element("p", study.wet_assay),
    audit,
  );
  return card;
}

export function renderStudies(main, { published, local }) {
  const collections = [
    ["Local studies", local],
    ["Studies in this release", published],
  ];
  for (const [label, studies] of collections) {
    if (!studies.length) continue;
    const section = element("section");
    const header = element("div", "", "sectionhead");
    header.append(element("h2", label), element("small", "Read only"));
    const grid = element("div", "", "study-grid");
    for (const study of studies) grid.append(studyCard(study));
    section.append(header, grid);
    main.append(section);
  }
  if (!local.length && !published.length) {
    main.append(element("p", "No preregistrations found."));
  }
  main.append(
    element(
      "p",
      "Each chart uses its own scale. The 95% confidence interval uses resampling of batches and biological units. The other ranges show sensitivity to noise, losses and batch omission. External prospective F3 and clinical F4 remain blocked.",
      "note",
    ),
  );
}
