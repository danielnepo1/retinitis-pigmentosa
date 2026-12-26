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
  result.append(details, sources(study.pmids));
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
    el("p", follow.next),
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
      { study: experiment, atlas, priorities: nextStudies }[key](data, show),
    );
    if (tabs.getBoundingClientRect().top < 0)
      tabs.scrollIntoView({ block: "start" });
  }
  for (const [key, title] of [
    ["study", "Experiment"],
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
