// Verified public records only. Keep the operator's exploration when switching modules.
let current = "study",
  topic = "B",
  relation = "E09",
  question = "Q08";
const el = (tag, text = "", cls = "") => {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  return node;
};
const number = (x) => x.toFixed(3).replace("-", "−");
const interval = (xs) => xs.map(number).join(" to ");
function action(text, select, cls = "link") {
  const b = el("button", text, cls);
  b.onclick = select;
  return b;
}
function link(text, href) {
  const a = el("a", text, "link");
  a.href = href;
  if (href.startsWith("https:")) {
    a.target = "_blank";
    a.rel = "noopener noreferrer";
  }
  return a;
}
function sources(pmids) {
  const p = el("p", "", "flex");
  for (const id of pmids)
    if (/^\d+$/.test(id))
      p.append(
        link("PMID " + id, "https://pubmed.ncbi.nlm.nih.gov/" + id + "/"),
      );
  return p;
}
function section(title, tag) {
  const card = el("section", "", "card pad");
  if (tag) card.append(el("small", tag, "ds-tag"));
  card.append(el("h2", title));
  return card;
}
function fields(rows) {
  const dl = el("dl");
  for (const [name, value] of rows) dl.append(el("dt", name), el("dd", value));
  return dl;
}
function choose(label, options, value, change) {
  const group = el("label", label);
  const select = el("select");
  for (const [id, name] of options) select.add(new Option(name, id));
  select.value = value;
  select.onchange = () => change(select.value);
  group.append(select);
  return group;
}

// A common axis includes the reference and both interval endpoints.
function forest(r) {
  const chart = el("figure", "", "ds-chart");
  const rows = [
    ["Frozen rd10", r.prediction],
    ["Zero reference", 0],
    ["P23H at P18", r.observed, r.observed_ci],
    ["P23H at P12", r.p12, r.p12_ci],
  ];
  const extent = rows.flatMap(([, x, ci]) => ci || [x]);
  const min = Math.floor(Math.min(...extent) * 2) / 2;
  const max = Math.ceil(Math.max(...extent) * 2) / 2;
  const pos = (x) => ((x - min) / (max - min)) * 100 + "%";
  chart.append(
    el("figcaption", "Rod-to-cone RNA balance · mutant minus WT (log₂)"),
  );
  for (const [label, x, ci] of rows) {
    const row = el("div", "", "ds-row");
    const track = el("div", "", "ds-track");
    track.style.setProperty("--zero", pos(0));
    if (ci) {
      const bar = el("i");
      bar.style.left = pos(ci[0]);
      bar.style.width = (100 * (ci[1] - ci[0])) / (max - min) + "%";
      track.append(bar);
      row.title = "Nominal 95% interval " + interval(ci);
    }
    const dot = el("b");
    dot.style.left = pos(x);
    track.append(dot);
    row.append(el("span", label), track, el("strong", number(x)));
    chart.append(row);
  }
  const axis = el("div", "", "ds-axis");
  for (let x = min; x <= max; x += 0.5) {
    const tick = el("small", String(x));
    tick.style.left = pos(x);
    axis.append(tick);
  }
  chart.append(
    axis,
    el(
      "small",
      "Points show contrasts. Lines show nominal 95% bootstrap intervals. P12 is secondary.",
    ),
  );
  return chart;
}

const scenarios = [
  ["primary", "Primary analysis", "At least 200 other genes, up to 10% mitochondrial RNA and at least 20 captures per class in every mouse."],
  ["strict", "Strict quality control", "At least 500 other genes, up to 5% mitochondrial RNA and at least 50 captures per class in every mouse."],
  ["assignment", "Alternative labels", "Also require Gngt1 in rods and both Arr3 and an opsin in cones. Mixed candidates remain excluded."],
  ["scaling", "Alternative denominator", "Exclude all six outcome genes from pooled library size. Labels and retained captures are unchanged."],
  ["veto", "Any opposite marker · post hoc", "D03-E1 excludes primary captures with even one marker of the opposite class. This is a stress test of label specificity."],
];
let scenario = "primary";

function fold(title, ...content) {
  const item = el("details");
  item.append(el("summary", title), ...content);
  return item;
}

function familyCheck(h) {
  const rows = Object.entries(h.contrasts).map(([key, row]) => [
    key.replaceAll("_", " "),
    number(row.h) + "  ·  " + interval(row.ci) + "  ·  " +
      (row.stable ? "sign stable" : "sign uncertain"),
  ]);
  return fold(
    "D01-E1 · Did all three families move together?",
    el("p", "F2 · Post hoc. Subtract the mean shift in Cnga and Pde6 ratios from the Gnat ratio shift. A common additive shift cancels. Values in log₂ with nominal 95% intervals by library."),
    fields(rows),
    el("p", "Only P23H at P18 kept its sign across checks. The cross-sectional age comparison includes zero. Bulk RNA cannot locate this difference in a cell class."),
  );
}

function chartRow(label, value, limit, cls = "") {
  const row = el("div", "", "ds-measure " + cls);
  const track = el("div");
  const bar = el("i");
  // Zero is always visible. All scenarios share a symmetric domain.
  bar.style.width = (50 * Math.abs(value)) / limit + "%";
  bar.style.left = 50 + (50 * Math.min(0, value)) / limit + "%";
  track.append(bar);
  row.append(el("span", label), track, el("strong", number(value)));
  return row;
}

function cellRNA(data, show) {
  const { single_cell: r, selectivity: annex, studies: { D03: study } } = data;
  const grid = el("div", "", "ds-grid");
  const left = section("RNA in captured rods and cones", "D03  /  Q08   ·   F2 exploratory   ·   rd10 P21");
  const right = section("Can we trust the cone labels?", "D03-E1   ·   F2 post hoc");
  const body = el("div");
  body.setAttribute("aria-live", "polite");
  const primary = r.variants.primary;
  const veto = annex.veto;
  const caveat = el("div", "", "ds-caution");
  const count = (g) => veto.cone.opposing[g].Gngt1 + " of " + primary.flow[g].cone;
  caveat.append(
    el("strong", "A rod marker appears in " + count("WT") + " primary WT cone captures."),
    el("p", "Gngt1 was also detected in " + count("rd10") + " primary rd10 cone captures. Removing every capture with an opposing marker leaves " +
      veto.cone.retained.WT + " WT and " + veto.cone.retained.rd10 + " rd10 cone captures."),
  );
  const options = choose("Compare analysis rules", scenarios, scenario, (value) => {
    scenario = value;
    draw();
  });
  const max = Math.ceil(2 * Math.max(...[...Object.values(r.variants), veto].flatMap(v =>
    ["rod", "cone"].flatMap(k => Object.values(v[k].genes || {}).map(Math.abs))))) / 2;
  function draw() {
    const row = scenario === "veto" ? veto : r.variants[scenario];
    const chart = el("figure", "", "ds-effect");
    chart.append(el("figcaption", "Relative RNA · rd10 minus WT (log₂)"));
    for (const [k, name] of [["rod", "Rods"], ["cone", "Cones"]]) {
      const result = row[k];
      const n = (g) => row.flow ? row.flow[g][k] : result.retained[g];
      if (result.status === "available") {
        chart.append(chartRow(name, result.delta, max, "ds-total " + k));
        for (const [gene, value] of Object.entries(result.genes))
          chart.append(chartRow(gene, value, max, k));
      } else {
        chart.append(el("strong", name + " unavailable · " + result.status, "ds-missing"));
      }
      chart.append(el("small", n("rd10").toLocaleString("en-US") + " rd10  ·  " +
        n("WT").toLocaleString("en-US") + " WT captures" +
        (result.sex_check ? "  ·  Same-sex contrasts " + result.sex_check : "")));
    }
    const axis = el("div", "", "ds-scale");
    for (const tick of ["−" + max, "0", "+" + max]) axis.append(el("small", tick));
    chart.append(axis);
    const difference = row.rod_minus_cone == null ? "Unavailable" : number(row.rod_minus_cone) + " log₂";
    body.replaceChildren(
      el("p", scenarios.find(([id]) => id === scenario)[2], "caption"),
      chart,
      fields([["Rod minus cone contrast", difference],
        ["What survived the checks?", "Only the rod direction persisted across all D03 checks. Strict QC retained just " +
          r.variants.strict.flow.WT.cone + " WT cone captures in total. No missing effect is treated as zero."]]),
    );
    if (row.flow)
      body.append(fold("Capture counts by group", fields(Object.entries(row.flow).map(([group, x]) =>
        [group, x.total + " input · " + x.qc + " passed QC · " + x.rod + " rod · " + x.cone +
          " cone · " + x.mixed + " mixed · " + x.unassigned + " unassigned"])) ,
        el("p", "Recovery after dissociation and filtering does not measure retinal cell numbers.")));
  }
  draw();
  left.append(
    el("p", "Two mice per genotype. We pooled transcripts within each mouse and weighted mice equally. These descriptive changes cannot establish absolute RNA per cell or visual function."),
    options, body,
    fold("How were cells selected?", fields([
      ["Rods", "At least two of Nrl, Nr2e3 and Gngt1."],
      ["Cones", "At least two votes among Arr3, Rxrg and either opsin (Opn1mw or Opn1sw together count once)."],
      ["Abstention", "Exclude mixed and unassigned captures. The six outcomes are excluded from our QC and labeling. The source matrix was already filtered."],
      ["Readout", study.observable + " The same-sex comparisons are descriptive checks. No population interval is estimated."],
    ])),
    sources(study.pmids),
    link("GSE183206 · GEO source", "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=" + data.single_cell_sources.series),
  );
  const values = (obj) => Object.entries(obj).map(([g, v]) => g + " " + number(v)).join("  ·  ");
  right.append(
    caveat,
    el("p", "Gngt1 is a label marker, distinct from the Gnat2 outcome. Ambient RNA, mixed captures and changes in cell state remain plausible. Detection alone cannot distinguish them."),
    sources(["35939447", "33367645"]),
    action("Apply the opposing marker rule", () => {
      options.querySelector("select").value = scenario = "veto";
      draw();
      options.querySelector("select").focus();
    }, "btn white"),
    el("h3", "How much depends on Gnat2?"),
    el("p", "Leaving Gnat2 out changes the primary cone contrast from " +
      number(primary.cone.delta) + " to " + number(r.sensitivity.cone.omit.Gnat2) + " log₂."),
    fields([["Primary Gnat shift relative to the other two genes",
      "Rods " + number(annex.scores.primary.rod) + "  ·  Cones " + number(annex.scores.primary.cone) + " log₂. A shared normalization factor cancels in this comparison."]]),
    fold("Omit one gene at a time", fields([["Rod contrast without", values(r.sensitivity.rod.omit)],
      ["Cone contrast without", values(r.sensitivity.cone.omit)]])),
    el("h3", "Next measurement"),
    el("p", study.next),
    action("Inspect D02 requirements →", () => show("composition"), "btn white"),
  );
  grid.append(left, right);
  return grid;
}

function readiness(data, show) {
  const s = data.composition;
  const grid = el("div", "", "ds-grid");
  const screen = section("What would make D02 testable?", "D02  ·  " + s.status + "  /  Data gate " + s.gate);
  screen.append(el("p", "No candidate here establishes the complete matched design. This was a targeted screen of metadata and methods."));
  const list = el("ul");
  for (const missing of s.missing) list.append(el("li", missing));
  screen.append(list, el("h3", "Candidate datasets"));
  for (const x of s.candidates) screen.append(fold(x.id, el("p", x.design),
    fields([["Limitation", x.reason], ["Permitted interpretation", x.use]]),
    link("Archive ↗", x.url), " · ", link("Methods ↗", x.methods)));
  screen.append(action("Open the separate RNA study →", () => show("cells"), "btn white"));
  const card = section("What can the bulk measurement identify?", "F1   ·   Synthetic example   ·   clinical_n = 0");
  const m = s.model, sample = m.example;
  const controls = el("div", "", "ds-design");
  const output = el("output");
  const inputs = {};
  for (const [k, label] of [["C", "Cell composition"], ["B", "Differential capture bias"]]) {
    const wrap = el("label", label + " (" + k + ") ");
    const slider = el("input");
    slider.type = "range";
    slider.min = "-2";
    slider.max = "2";
    slider.step = "0.05";
    slider.value = sample[k];
    const value = el("span");
    slider.oninput = () => {
      value.textContent = number(+slider.value);
      inputs[k] = +slider.value;
      output.textContent = "Conditional R + e = " + number(sample.Y - inputs.C - inputs.B);
    };
    wrap.append(value, slider);
    controls.append(wrap);
    inputs[k] = sample[k];
  }
  controls.append(output);
  controls.querySelectorAll("input").forEach(input => input.oninput());
  card.append(
    el("strong", m.equation),
    el("p", "Hold bulk Y at " + number(sample.Y) + " log₂. Change either assumption to see the remaining RNA term R plus error e. Slider ranges are arbitrary."),
    controls,
    fields([["Bulk alone", "Rank " + m.bulk_rank + ". Multiple combinations give exactly the same reading."],
      ["Add independent cell counts", "Rank " + m.counts_rank + ". RNA and capture bias are still confounded."],
      ["Also measure bias independently", "Rank " + m.joint_rank + " under idealized linear assumptions. Measurement error and repeatability still matter."]]),
    el("p", "D02 has no calibrated margin or sample size. This illustration uses no measured effects from D01 or D03."),
  );
  grid.append(screen, card);
  return grid;
}

function experiment(data, show) {
  const {
    result: r,
    studies: { D01: study, D02: follow },
    design,
  } = data;
  const grid = el("div", "", "ds-grid");
  const result = section(
    study.title,
    "D01  /  Q08    ·    F2    ·    Retrospective mouse study",
  );
  const verdict = el("div", "", "ds-verdict");
  verdict.append(
    el("span", r.verdict, "chip ochre"),
    el("strong", "Direct transfer had greater error than the zero reference."),
  );
  result.append(
    verdict,
    forest(r),
    fields([
      [
        "Absolute error at P18",
        number(r.error) +
          " for transfer, " +
          number(r.reference_error) +
          " for zero.",
      ],
      [
        "Gain over zero",
        number(r.gain) +
          " log₂ · nominal 95% interval " +
          interval(r.gain_ci) +
          ".",
      ],
      [
        "Scope",
        "The retrospective comparison refutes the predicted gain over zero. Bulk RNA does not measure cell death or vision.",
      ],
    ]),
  );
  const details = el("details");
  details.append(
    el("summary", "Study design and sensitivity checks"),
    fields([
      [
        "Training",
        "GSE169527 · rd10 P24, 3 mutant and 2 WT libraries. Saline groups only.",
      ],
      [
        "Test",
        "GSE334684 · P23H, 6 mutant and 5 WT libraries at each age. No fitted calibration.",
      ],
      ["Measurement", study.observable],
      ["Verification", "Stored aggregates checked here. Replaying the study requires the original GEO count tables."],
      ["Competing explanation", study.rival],
      ["Rejection rule", study.falsifier],
      ["P18 interval", interval(r.observed_ci)],
      ["P12 interval", interval(r.p12_ci)],
      ["Gain after training resampling", interval(r.refit_gain_ci)],
      ["Omit one library", interval(r.sensitivity.omit_library_gain)],
      [
        "Uncertainty",
        "10,000 resamples by library within arms. " + study.limitations,
      ],
    ]),
  );
  result.append(details, familyCheck(data.heterogeneity), sources(study.pmids));
  const right = section(follow.title, "D02    ·    Proposed follow-up");
  right.append(
    el("p", follow.rationale),
    fields([
      ["Competing explanation", follow.rival],
      ["Prediction", follow.prediction],
      ["What could refute it?", follow.falsifier],
    ]),
  );
  const box = el("div", "", "ds-design");
  box.append(
    el("strong", "F1 · Synthetic measurement check · clinical_n = 0"),
    el(
      "p",
      "Bulk RNA constrains only the sum of both terms. Under ideal assumptions, independent cell counts raise the model rank from " +
        design.bulk_rank +
        " to " +
        design.joint_rank +
        " and separate the terms.",
    ),
  );
  right.append(
    box,
    el("p", "If capture bias varies, counts alone no longer separate the terms. " + follow.next),
    action("Inspect D02 requirements →", () => show("composition"), "btn white"),
    action("Explore D03 cell RNA →", () => show("cells"), "btn white"),
    action(
      "Explore rod mechanisms →",
      () => {
        topic = "B";
        relation = "E09";
        question = "Q08";
        show("atlas");
      },
      "btn white",
    ),
  );
  grid.append(result, right);
  return grid;
}

function molecule(s) {
  const card = section(
    "Rhodopsin",
    "Experimental structure    ·    " + s.pdb + " / " + s.chain,
  );
  const canvas = el("canvas");
  canvas.width = 820;
  canvas.height = 540;
  canvas.setAttribute("role", "img");
  canvas.setAttribute(
    "aria-label",
    "Rotatable C-alpha trace of rhodopsin, with proline 23 highlighted.",
  );
  const label = el("label", "Rotate structure");
  const slider = el("input");
  slider.type = "range";
  slider.min = "0";
  slider.max = "360";
  slider.value = "35";
  label.append(slider);
  const ranges = [2, 3, 4].map((i) => {
    const a = s.points.map((p) => p[i]);
    return (Math.min(...a) + Math.max(...a)) / 2;
  });
  const draw = () => {
    const ctx = canvas.getContext("2d"),
      t = (Number(slider.value) * Math.PI) / 180;
    const points = s.points.map(([n, , a, b, c]) => {
      const x = a - ranges[0],
        y = b - ranges[1],
        z = c - ranges[2];
      return {
        n,
        x: x * Math.cos(t) - y * Math.sin(t),
        y: -z,
        depth: x * Math.sin(t) + y * Math.cos(t),
      };
    });
    const scale = Math.min(
      340 / Math.max(...points.map((p) => Math.abs(p.x))),
      225 / Math.max(...points.map((p) => Math.abs(p.y))),
    );
    ctx.clearRect(0, 0, 820, 540);
    for (const p of points) {
      p.x = 410 + p.x * scale;
      p.y = 270 + p.y * scale;
    }
    const lines = points
      .slice(1)
      .map((p, i) => [points[i], p])
      .filter(([p, q]) => p.n + 1 === q.n);
    lines.sort(([a], [b]) => a.depth - b.depth);
    ctx.lineWidth = 6;
    ctx.lineCap = "round";
    for (const [p, q] of lines) {
      ctx.strokeStyle =
        "hsl(172 62% " + Math.min(85, Math.max(30, 56 + p.depth)) + "%)";
      ctx.beginPath();
      ctx.moveTo(p.x, p.y);
      ctx.lineTo(q.x, q.y);
      ctx.stroke();
    }
    const pro = points.find((p) => p.n === 23);
    ctx.fillStyle = "#ffd092";
    ctx.beginPath();
    ctx.arc(pro.x, pro.y, 10, 0, Math.PI * 2);
    ctx.fill();
    const labelX = pro.x > 410 ? 145 : 675;
    ctx.lineWidth = 2;
    ctx.strokeStyle = ctx.fillStyle;
    ctx.beginPath();
    ctx.moveTo(pro.x, pro.y);
    ctx.lineTo(labelX, pro.y);
    ctx.stroke();
    ctx.font = "bold 31px sans-serif";
    ctx.fillText("Pro23", labelX === 145 ? 38 : 686, pro.y + 9);
  };
  slider.oninput = draw;
  draw();
  card.append(
    canvas,
    label,
    el("p", s.description),
    link("PDB 5W0P", "https://www.rcsb.org/structure/5W0P"),
    " · ",
    link(
      "Human variant in ClinVar",
      "https://www.ncbi.nlm.nih.gov/clinvar/variation/13013/",
    ),
  );
  return card;
}

function atlas(data, show) {
  const { nodes, edges, conflicts } = data.network;
  const grid = el("div", "", "ds-grid");
  const left = section(
    "Explore the evidence",
    "Schematic atlas    ·    " + nodes.length + " topics",
  );
  const body = el("div");
  const labels = Object.fromEntries(nodes.map((n) => [n.id, n.label]));
  const topics = el("label", "Retinal structure or process");
  const selector = el("select");
  for (const level of new Set(nodes.map((n) => n.scale))) {
    const group = el("optgroup");
    group.label = level[0].toUpperCase() + level.slice(1);
    for (const n of nodes.filter((n) => n.scale === level))
      group.append(new Option(n.label, n.id));
    selector.append(group);
  }
  selector.value = topic;
  selector.onchange = () => {
    topic = selector.value;
    update();
  };
  topics.append(selector);
  left.append(topics, body);
  const right = el("div");
  function update() {
    const node = nodes.find((n) => n.id === topic);
    const choices = edges.filter((e) => node.edges.includes(e.id));
    const edge = choices.find((e) => e.id === relation) || choices[0];
    relation = edge.id;
    if (!edge.questions.includes(question)) question = edge.questions[0];
    const route = el("div", "", "ds-route");
    const jump = (id) =>
      action(labels[id], () => {
        topic = selector.value = id;
        update();
      });
    route.append(
      jump(edge.source),
      el("strong", edge.delay ? "→" : "?"),
      jump(edge.target),
    );
    const hypothesis = el("div");
    const selectEdge = choose(
      "Proposed relation",
      choices.map((e) => [e.id, e.id + " · " + e.process]),
      relation,
      (val) => {
        relation = val;
        update();
        body.querySelector("select").focus();
      },
    );
    const uncertainty =
      edge.sign === "?"
        ? "Sign unresolved"
        : (edge.sign === "+" ? "Positive" : "Negative") + " sign proposed";
    hypothesis.append(
      route,
      el("strong", edge.process),
      el(
        "p",
        uncertainty +
          (edge.delay
            ? " · proposed lag of one logical step"
            : " · temporal order unresolved"),
      ),
      fields([
        ["Context", edge.context],
        ["Design and confidence", edge.design + " · " + edge.confidence],
        ["Support", edge.support],
        ["Counterevidence or caveat", edge.against],
        ["Measurement limits", edge.limitations],
        ["Alternative", edge.alternative],
        ["What would weaken it?", edge.falsifier],
      ]),
      sources(edge.pmids),
    );
    const check = conflicts.length
      ? conflicts.join(" · ")
      : "No same-context sign conflicts or instantaneous cycles flagged. Competing mechanisms remain possible.";
    body.replaceChildren(
      el("p", node.description),
      selectEdge,
      hypothesis,
      el("p", check, "caption"),
    );
    const q = data.questions[question];
    const card = section("Linked question", "Origins    ·    " + question);
    card.append(
      choose(
        "Choose a question",
        edge.questions.map((k) => [k, k + " · " + data.questions[k].title]),
        question,
        (val) => {
          question = val;
          update();
          right.querySelector("select").focus();
        },
      ),
      el("h3", q.title),
      fields([
        ["Evidence to date", q.evidence],
        ["Rivals", q.rivals],
        ["Measurements needed", q.observable],
        ["Falsifying observation", q.falsifier],
      ]),
      sources(q.pmids),
    );
    if (["Q01", "Q08"].includes(question))
      card.append(
        action("Open D01 result →", () => show("study"), "btn white"),
      );
    right.replaceChildren(card);
    if (["E01", "E02"].includes(relation))
      right.append(molecule(data.structure));
    else
      right.append(
        action(
          "Open rhodopsin structure · 5W0P →",
          () => {
            topic = selector.value = "proteins";
            relation = "E01";
            question = "Q02";
            update();
            right.querySelector("input").focus();
          },
          "btn white",
        ),
      );
  }
  update();
  grid.append(left, right);
  return grid;
}

function nextStudies(data, show) {
  const grid = el("div", "", "ds-grid");
  const list = section(
    "Which measurements distinguish rivals?",
    "Data priorities    ·    Editorial scores",
  );
  list.append(
    el(
      "p",
      "These six designs need additional data. Scores use a 0–3 scale for each factor, weighted threefold for information and falsifiability. Higher scores favor a data search. They do not estimate efficacy.",
    ),
  );
  for (const row of data.priorities) {
    const item = el("details");
    const summary = el("summary", row.id + " · " + row.title);
    summary.append(el("span", row.score + " / 42", "chip gray"));
    const factors = Object.entries(row.factors)
      .map(
        ([key, v]) =>
          key.replaceAll("_", " ") + " " + v + " × " + data.weights[key],
      )
      .join(" · ");
    item.append(
      summary,
      fields([
        ["Follow-up blocked by missing data", row.rationale],
        ["Next test", row.next],
        ["Score calculation", factors],
      ]),
      action("Inspect " + row.question + " →", () => {
        const edge = data.network.edges.find((e) =>
          e.questions.includes(row.question),
        );
        topic = edge.source;
        relation = edge.id;
        question = row.question;
        show("atlas");
      }),
    );
    list.append(item);
  }
  const log = section("Research history", "Local decision record");
  log.append(
    el(
      "p",
      "The history preserves the failed test when a revised question is proposed.",
    ),
  );
  for (const event of data.history) {
    const entry = el("div", "", "ds-event");
    entry.append(
      el("strong", event.id + " · " + event.status),
      el("p", event.note),
    );
    log.append(entry);
  }
  log.append(
    link("Open ongoing and archived Scientist studies →", "#scientist"),
  );
  grid.append(list, log);
  return grid;
}

// Cycle 3 uses only the verified dossier. No per-mouse traces or external requests.
function captureStudy({ singlecell, discordance, subsets }) {
  const card = section("Which class shifts more?", "D03 · F2 · P21 rd10 minus WT");
  const extra = {
    alternate: "E2 · Both Nrl and Nr2e3 for rods, at least two of Gngt2, Pde6h and Cngb3 for cones.",
    agreement: "E2 · Keep only same-class calls shared by primary and alternate.",
    without_primary_rods: "E3 · Remove primary rod calls from alternate cones. Keep alternate rods.",
    without_primary_rods_or_mixed: "E3 · Also remove primary mixed calls from alternate cones.",
  };
  const titles = {
    alternate: "E2 · Alternate markers",
    agreement: "E2 · Shared calls",
    without_primary_rods: "E3 · Exclude primary rod calls",
    without_primary_rods_or_mixed: "E3 · Exclude rod and mixed calls",
  };
  const rules = [...scenarios, ...Object.entries(extra).map(([k, note]) => [k, titles[k], note])];
  const body = el("div", "", "c3-capture");
  body.setAttribute("aria-live", "polite");
  function draw(key) {
    const row = singlecell.variants[key] || discordance.variants[key];
    const chart = el("figure", "", "ds-effect");
    chart.append(el("figcaption", "Relative panel shift and Gnat selectivity S · log₂"));
    for (const [label, x, cls] of [
      ["Rods", row.rod.delta, ""], ["Cones", row.cone.delta, "cone"],
      ["Rod S", row.rod.S, ""], ["Cone S", row.cone.S, "cone"],
      ["R − C", row.rod_minus_cone, "ds-total"],
    ]) {
      chart.append(x == null ? el("span", label + " unavailable", "ds-missing") :
        chartRow(label, x, 1.5, cls));
    }
    chart.append(el("small", "−1.5 to +1.5 · center line at zero · R − C compares panels"));
    const flow = el("div", "", "c3-flow");
    for (const group of ["WT", "rd10"]) {
      const f = (row.flow || singlecell.variants.alternate.flow)[group];
      const entry = el("div");
      entry.append(el("strong", group + " · " + singlecell.n_per_group + " mice"),
        el("p", "Both retinas per mouse → one library per mouse"),
        el("p", f.total.toLocaleString("en-US") + " barcodes → " + f.qc.toLocaleString("en-US") + " pass QC"));
      for (const kind of ["rod", "cone"]) {
        const n = row.flow ? f[kind] : row[kind].retained[group];
        entry.append(el("p", n.toLocaleString("en-US") + " " + kind + " calls · " + row[kind].covered[group] +
          "/" + singlecell.n_per_group + " mice covered"));
      }
      flow.append(entry);
    }
    body.replaceChildren(el("p", rules.find(x => x[0] === key)[2]), chart, flow);
    if (row.cone.status !== "available") body.append(el("p", "Cones · " + row.cone.status, "ds-caution"));
  }
  card.append(el("p", "The panel order reverses under alternate labels. Cone S stays negative where measurable."),
    choose("Capture rule", rules, "alternate", draw), body,
    el("small", "Marker-defined captures only. Empty droplets and independent labels missing. Ambient correction BLOCKED."),
    fold("E4 · Add categories to the shared cone set",
      el("p", "Alternate rods stay fixed. Each row adds the listed primary calls among alternate cones. Rows share animals."),
      fields(subsets.rows.map(r => [r.added.join(" + ") || "Shared cones only",
        "R − C " + number(r.rod_minus_cone) + " · cone S " + number(r.cone.S)])),
      el("p", "All additions reverse the sign here. Small differences near zero have no population precision estimate.")),
    sources(["35413909"]));
  draw("alternate");
  return card;
}

function regionalReference(r) {
  const card = section("How far can region move the ratio?", "D04 · F2 · P21 reporter controls");
  const a = r.regions.inferior.means, b = r.regions.superior.means;
  const L = w => {
    const [g, c, p] = a.map((x, i) => (1-w)*x + w*b[i]);
    return Math.log2(g / Math.sqrt(c*p));
  };
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const shape = (tag, attrs, value = "") => {
    const node = document.createElementNS(svg.namespaceURI, tag);
    Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));
    node.textContent = value;
    svg.append(node);
    return node;
  };
  svg.setAttribute("viewBox", "0 0 344 194");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Log ratio increases from " + number(L(0)) + " to " + number(L(1)));
  const x = w => 50 + 275*w, y = v => 157 - 129*(v-r.extrema.min)/r.extrema.span;
  for (const weight of [0, 0.5, 1]) {
    const level = r.extrema.min + weight*r.extrema.span;
    shape("line", {x1: x(0), x2: x(1), y1: y(level), y2: y(level), stroke: "#cedee2"});
    shape("text", {x: 3, y: y(level)+4}, number(level));
    shape("text", {x: x(weight), y: 181, "text-anchor": "middle"}, weight*100 + "%");
  }
  const coords = Array.from({length: 101}, (_, i) => [x(i/100), y(L(i/100))].join(","));
  shape("polyline", {fill: "none", stroke: "var(--teal)", "stroke-width": 3, points: coords.join(" ")});
  const dot = shape("circle", {r: 6, fill: "var(--ink)", stroke: "white", "stroke-width": 2});
  const label = el("label", "Superior contribution to mean CPM"), slider = el("input");
  slider.type = "range";
  slider.min = 0;
  slider.max = 100;
  slider.value = 50;
  label.append(slider);
  const result = el("output");
  slider.oninput = () => {
    const w = Number(slider.value)/100;
    dot.setAttribute("cx", x(w));
    dot.setAttribute("cy", y(L(w)));
    result.textContent = slider.value + "% superior · L(w) = " + L(w).toFixed(6) + " log₂";
  };
  slider.oninput();
  card.append(el("p", "Gnat2 relative to the geometric mean of Cnga3 and Pde6c. " +
    r.regions.inferior.cells + " inferior and " + r.regions.superior.cells + " superior cones. Animal key missing."),
    svg, label, result, fields([
      ["Two fixed profiles", r.extrema.span.toFixed(6) + " log₂ across all mixtures"],
      ["Omit one capture", interval(r.omit_cell_range) + " log₂ · influence only"],
      ["Four opsin strata", number(r.opsin_strata.span) + " log₂ · proxy groups"],
    ]), el("p", "No diseased cones in this calculation. It cannot estimate a fraction of disease explained.", "ds-caution"),
    sources(["36454759"]));
  return card;
}

function syntheticDesign(b) {
  const card = section("What can the measurements identify?", "D02 · F1 scenarios · clinical n = 0");
  const output = el("div"), list = el("div", "", "c3-design");
  output.setAttribute("aria-live", "polite");
  const components = {C: "cell counts", B: "bias", U: "within-stratum shift", M: "mixture", R: "combined RNA shift"};
  const cases = {A: "loss", B: "regulation", C: "capture", D: "mixture", E: "combination"};
  function draw(d) {
    [...list.children].forEach(t => t.setAttribute("aria-pressed", t.value === d.id));
    const collisions = d.collisions.map(group => group.map(k => cases[k]).join(" / "));
    output.replaceChildren(fields([
      ["Identifiable in this model", d.identified.map(k => components[k]).join(", ") || "No separate component"],
      ["Identical readings without noise", collisions.join(" · ") || "All five example patterns separate"],
    ]));
  }
  for (const d of b.designs) {
    const button = action(d.title, () => draw(d), "");
    button.append(el("strong", "Rank " + d.rank + "/4"));
    button.value = d.id;
    list.append(button);
  }
  draw(b.designs[2]);
  const band = el("div", "", "c3-bands");
  for (const [text, bounds] of [["Paired Y − C", b.envelope.paired_interval],
    ...[b.envelope, b.wider_envelope].map(e => ["Bias ±" + e.bias[1], e.bounds])]) {
    const row = el("div"), line = el("i");
    line.style.left = (bounds[0]+1.25)/1.5*100 + "%";
    line.style.width = (bounds[1]-bounds[0])/1.5*100 + "%";
    row.append(line);
    band.append(el("small", text + " · " + interval(bounds)), row);
  }
  card.append(el("p", "Select a cumulative measurement set. Class RNA can share the same bias as bulk."), list, output,
    el("h3", "Synthetic residual envelope · log₂"), band,
    el("p", "Vertical line marks zero. The paired interval expands with bias uncertainty. No calibrated margin. D02 remains " + b.envelope.state + "."));
  return card;
}

function causalMap({ cycle3, questions }) {
  const card = section("Which observation would change the conclusion?", "Origins · hypothetical paths");
  const rows = cycle3.hypotheses.rows;
  const body = el("div");
  function draw(id) {
    const h = rows.find(x => x.id === id), graph = el("div", "", "c3-path"), evidence = el("div");
    evidence.setAttribute("aria-live", "polite");
    const views = [
      ["Evidence", [["Observation", h.observed], ["Evidence boundary", h.grade]]],
      ["Challenge", [["Competing explanation", h.rival], ["What remains unknown", h.unknown]]],
      ["Test", [["Directional prediction", h.prediction], ["Would challenge it", h.refute],
        ["Required measurement", h.assay], ["Unit and confounders", h.unit], ["Next step", h.next]]],
    ];
    function inspect(i) {
      [...graph.children].forEach((b, j) => b.setAttribute("aria-pressed", i === j));
      evidence.replaceChildren(fields(views[i][1]));
    }
    h.path.forEach((node, i) => {
      const b = action(node, () => inspect(i), "");
      b.prepend(el("small", views[i][0]));
      graph.append(b);
    });
    inspect(0);
    body.replaceChildren(el("h3", h.qid + " · " + questions[h.qid].title),
      el("p", "Choose a node to examine the evidence, rival or missing test. Arrows are hypotheses."),
      graph, evidence, sources(h.pmids), link("Open Retina Origins →", "#origins"));
  }
  card.append(choose("Hypothesis", rows.map(h => [h.id, h.title]), rows[0].id, draw), body);
  draw(rows[0].id);
  return card;
}

function cycleThree(data) {
  const c = data.cycle3, grid = el("div", "", "ds-grid c3");
  const screen = section("Independent replication", "Cohort screen · metadata only");
  screen.classList.add("c3-wide");
  const rows = c.cohorts.candidates;
  screen.append(el("p", rows.length + " candidates. " + c.cohorts.blocked));
  for (const r of rows) {
    const detail = fold(r.id + " · " + r.genotype + " · " + r.decision.replaceAll("_", " "),
      el("p", r.reason), fields([
        ["Design", [r.age, r.region, r.modality].join(" · ")],
        ["Unit and grouping", [r.unit, r.n_confirmed, r.pools].join(" · ")],
        ["Linkage and controls", r.animal_region + " · " + r.controls],
        ["Exposure and overlap", r.exposure + " · " + r.overlap],
        ["Access", [r.files, r.cost, r.license].join(" · ")],
      ]), link("Source record →", r.url), sources(r.pmids));
    screen.append(detail);
  }
  grid.append(captureStudy(c), regionalReference(c.regional), syntheticDesign(c.bench), causalMap(data), screen);
  return grid;
}

export function renderDiscovery(main, data) {
  const root = el("div", "", "discovery");
  const head = el("div", "", "top"),
    intro = el("div");
  intro.append(
    el("h1", "Retina Discovery"),
    el(
      "p",
      "Compare predictions with measurements and follow the evidence behind each hypothesis.",
    ),
  );
  const download = link("Export dossier ↓", "/v4/discovery");
  download.className = "btn white";
  download.download = "discovery.json";
  head.append(intro, download);
  const tabs = el("div", "", "ds-tabs");
  const content = el("div");
  function show(key) {
    current = key;
    for (const b of tabs.children)
      b.setAttribute("aria-pressed", b.value === key);
    content.replaceChildren(
      { study: experiment, cycle3: cycleThree, cells: cellRNA, composition: readiness, atlas, priorities: nextStudies }[key](data, show),
    );
    if (tabs.getBoundingClientRect().top < 0)
      tabs.scrollIntoView({ block: "start" });
  }
  for (const [key, title] of [
    ["study", "Experiment"],
    ["cycle3", "Cycle 3"],
    ["cells", "Cell RNA"],
    ["composition", "Composition"],
    ["atlas", "Atlas & evidence"],
    ["priorities", "Priorities & history"],
  ]) {
    const b = action(title, () => show(key), "");
    b.value = key;
    tabs.append(b);
  }
  root.append(head, tabs, content);
  main.replaceChildren(root);
  show(current);
}
