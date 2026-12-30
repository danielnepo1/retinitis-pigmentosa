import { createVolume, palette } from "./volume.js";
import { renderDiscovery } from "./discovery.js";
import { renderStudies } from "./scientist.js";
const $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
const main = $("main"),
  tabs = {
    anatomy: "Anatomy",
    discovery: "Discovery",
    observatory: "Observatory",
    rho: "RHO",
    energy: "Energy",
    function: "Retinal Function",
    tissues: "Tissues",
    progression: "Disease Progression",
    validation: "Validation",
    scientist: "Scientist Studies",
    origins: "Causal Investigation",
  };
const names = {
  oct: "Manual contours",
  oct_auto: "Automatic segmentation",
  rho: "Rhodopsin",
  energy: "Metabolism",
  erg: "Electroretinogram",
  tissue: "Tissues and organoids",
  progression: "Synthetic progression",
};
const ico = (id) =>
  `<svg class="icon" aria-hidden="true"><use href="/studio/ui.svg#${id}"/></svg>`;
const dot = (color) => `<i class="dot" style="--c:${color}"></i>`;
const fmt = (v, d = 2) =>
  Number.isFinite(v)
    ? v.toLocaleString("en-US", {
        minimumFractionDigits: d,
        maximumFractionDigits: d,
      })
    : "—";

const interval = ([a, b], d = 3) => `${fmt(a, d)} to ${fmt(b, d)}`;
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
    "Scope and limitations",
    `<ul>${items.map((v) => `<li>${v}</li>`).join("")}</ul><p class="caption">${sources}</p>`,
  );
const select = (id, name, items) =>
  `<label>${name}<select id="${id}">${items.map(([id, title]) => `<option value="${id}">${title}</option>`).join("")}</select></label>`;
const link = (url, title) =>
  `<a class="link" target="_blank" rel="noopener noreferrer" href="${url}">${title}</a>`;
const src = (name, label) =>
  link(
    "/matrix/guide/" +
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
      ? { method: "POST", headers: { "X-Retina-English": "1", "X-Retina": "3" } }
      : {
          cache: "no-store",
          headers: { "X-Retina-English": route === "origins" ? "schema-1" : "1" },
        },
  );
  if (!resp.ok)
    throw new Error((await resp.json()).error || "Request unavailable.");
  return resp.json();
}
function actions(key) {
  const active = state.available.includes(key);
  return `<div class="actions">${active ? `<button class="btn white" data-run="${key}">${ico("rotate-ccw")} Recalculate</button>` : chip("Original unavailable", "gray")}<a class="btn" href="/v3/report/${key}" download="matrix-${key}.json">${ico("download")} Export JSON</a></div>`;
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
        ? ico("clock-3") + " Calculating…"
        : ico("rotate-ccw") + " Recalculate";
  }
  for (const b of $$("[data-job]"))
    b.textContent =
      {
        PASS: "Reproduced",
        FAIL: "Mismatch or failure",
        RUNNING: "Calculating…",
      }[state.jobs[b.dataset.job]] || "No recalculation in this session";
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
                  ? " · Identical to the published result"
                  : " · Recalculation failed"),
            );
      } catch {
        toast("Connection lost. Refresh the page.");
      }
    }, 900);
}
document.addEventListener("click", async (e) => {
  const download = e.target.closest('a[download][href^="/v3/report/"], a[download][href="/v4/studies"]');
  if (download) {
    e.preventDefault();
    try {
      const response = await fetch(download.href, {
        cache: "no-store",
        headers: { "X-Retina-English": "1" },
      });
      if (!response.ok) throw new Error("Report unavailable.");
      const link = document.createElement("a");
      link.href = URL.createObjectURL(await response.blob());
      link.download = download.download;
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    } catch (error) {
      toast(error.message);
    }
    return;
  }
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
  options.push(["avg", "Mean of 12"]);
  const origins = [
    ["manual", "Manual contours"],
    ["auto", "Automatic · initial"],
    ["paired", "Automatic · exploratory"],
  ];
  const controls = [
    ["out", "zoom-out", "Zoom out"],
    ["in", "zoom-in", "Zoom in"],
    ["reset", "rotate-ccw", "Reset view"],
  ];
  const tiles = ["Observation", "Reconstruction", "Absolute error"];
  main.innerHTML =
    top(
      "oct",
      "Retinal reconstruction",
      `OCT5k · ${d.volumes} healthy volumes, ${d.scans} scans and ${d.hidden} scans held out for evaluation.`,
    ) +
    `<div class="grid">
 <section class="scene"><div class="scenehead"><div class="flex"><h3>3D OCT volume</h3>${chip("F2 · Reanalysis")}</div>
 <div class="controls">${controls.map(([id, icon, title]) => `<button id="${id}" class="reset" title="${title}" aria-label="${title}">${ico(icon)}</button>`).join("")}</div></div>
 <div id="mesh"></div><div class="legend" id="layers"></div></section>
 <aside class="card pad panel"><div class="cardtop"><h3>Analysis controls</h3>${ico("settings-2")}</div>
 <div class="fields">${select("volume", "Sample", options)}${select(
   "method",
   "Interpolation",
   [
     ["spline", "Cubic spline"],
     ["linear", "Linear"],
   ],
 )}</div>
 ${select("origin", "Anchor source", origins)}
 <label><span class="rangeSteps">Held-out scan <b id="cutLabel"></b></span><input id="cut" type="range" min="0" value="0" max="0"></label>
 <label><span class="rangeSteps">Visual separation <b id="spreadLabel">70%</b></span><input id="spread" type="range" min="0" max="150" value="70"></label>
 <div class="call">${ico("move-3d")}<span id="guide">Drag to rotate. Select a boundary to isolate it. Depth indicates scan order.</span></div></aside></div>
 ${section("Scan comparison", segments("display", ["Boundaries", "Error map"]) + '<button id="reveal" class="btn white">Hide reference</button>')}
 <div class="thirds" id="cutPanels">${tiles.map((s, i) => `<section class="card"><div class="cardtop chartbox"><h3>${s}</h3><small class="letter" id="tag${i}"></small></div><canvas id="graph${i}" width="768" height="336" tabindex="0" aria-label="${s}. Use arrow keys to change columns."></canvas><div class="footline" id="read${i}"></div></section>`).join("")}</div>
 <div id="cutNote" class="note"></div><details id="slices" class="card pad"><summary>View all held-out scans for this sample</summary><div id="sliceScores"></div></details><div id="summary"></div>`;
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
    $("#cutLabel").textContent = `${cut + 1} of ${view.cuts}`;
    $("#layers").innerHTML =
      heat && show
        ? `<span>${dot("#218e99")}0 px</span><span>${dot("#ffe27f")}3 px</span><span>${dot("#fe6143")}≥ 7 px</span><span>Thickness error</span>`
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
        `<button class="link" data-index="${index}">Scan ${j + 1}</button>`,
        fmt(lin, 3),
        fmt(spl, 3),
        fmt(lin - spl, 3),
        fmt(cutScore("readers", j), 3),
      ];
    });
    $("#sliceScores").innerHTML =
      table(
        [
          "Scan",
          "Linear MAE",
          "Spline MAE",
          "Spline gain",
          "Intergrader difference",
        ],
        rows,
      ) +
      "<p class='caption'>Values in pixels for the selected anchor source. Positive gain favors the spline. The mean absolute difference between pairs of graders describes reference variability. It is not a prediction interval.</p>";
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
      frame ? "OCT + CONSENSUS" : "CONSENSUS",
      m === "spline" ? "SPLINE" : "LINEAR",
      "THICKNESS",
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
        c.fillText("Hidden reference", 384, 172);
        c.textAlign = "left";
        read.textContent = "Reveal after inspecting the prediction";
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
        ? " Column " + (gap[1] + 1) + " without consensus, excluded from the reference."
        : "";
    $("#cutNote").innerHTML =
      ico("scan-line") +
      `<div>${id === "avg" ? "Unaligned mean of 12 volumes. " : ""}${show ? `<b>Mean scan error ${cut + 1} · ${fmt(mae)} px</b> with ${m === "spline" ? "spline" : "linear interpolation"}. ${m === "spline" ? `The linear baseline scored ${fmt(baseline)} px. ` : ""}` : "Error will appear when you reveal the reference. "}${show ? "Intergrader difference in the selected block · " + fmt(view.disagreement[cut][x]) + " px. " : ""}Thickness extends from the ILM to the OBRPE. Each point represents four columns of the 512 px grid. We calculate error before averaging. The 3D spacing is illustrative.${warning}</div>`;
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
        toast("Image unavailable. Showing manual consensus.");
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
    $("#cutLabel").textContent = "Loading…";
    $("#cutNote").textContent = "Checking data…";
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
          ? "Exploratory fit after inspecting errors. A new sample is needed to test it."
          : id === "avg"
            ? "Mean of 12 volumes with 19 scans each, without foveal registration. Select a layer to isolate it."
            : "Drag to rotate. Select a boundary to isolate it. Depth indicates scan order.";
      loadImage();
      render();
      summarize();
      cutTable();
    } catch (err) {
      if (!stop() && stamp === request) {
        $("#cutNote").textContent = err.message;
        $("#cutLabel").textContent = "Unavailable";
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
      ["Automatic · initial", a.metrics],
      ["Automatic · exploratory", a.exploratory.metrics],
    ];
    $("#summary").innerHTML =
      section("Evaluation of 20 volumes", chip("F2 · Reanalysis")) +
      stats([
        [
          "Error with manual anchors",
          fmt(f.mae, 3),
          "px",
          m === "spline" ? "Cubic spline" : "Linear interpolation",
        ],
        [
          "Spline gain",
          fmt(gain.mean, 3),
          "px",
          `95% CI for ${interval([gain.low, gain.high])}`,
        ],
        [
          "Initial automatic error",
          fmt(a.metrics[m].mae, 3),
          "px",
          "Two outer boundaries",
        ],
        [
          "Manual disagreement",
          fmt(d.disagreement, 3),
          "px",
          "Between pairs of graders",
        ],
      ]) +
      note(
        "The spline reduced mean thickness error but increased mean position error across the five boundaries. Shifts in the same direction can cancel out during subtraction. The gain interval assumes independent volumes and fixed predictions.",
      ) +
      `<div class="pair">${card(
        "Mean thickness error in px",
        table(
          ["Anchors", "Linear", "Spline"],
          rows.map(([s, v]) => [s, fmt(v.linear.mae, 3), fmt(v.spline.mae, 3)]),
        ) +
          `<p class="caption">At the anchors, the initial segmentation error was ${fmt(a.metrics.anchors.mae)} px. The exploratory revision used known errors. The first version remains the primary automatic comparator.</p>`,
      )}
  ${card(
    "Localization error in px",
    table(
      ["Boundary", "Linear", "Spline", "Linear P95", "Spline P95"],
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
          "The analysis uses 275 anchor scans and 255 held-out scans across five splits. One held-out column without consensus was excluded. The viewer groups valid points into blocks.",
        ],
        src("OCT", "Method and sources") +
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
      ? "Hide reference"
      : "Reveal reference";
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
      "Validation and reproduction",
      "Each recalculation checks the full result against the release hash. Individual data are excluded from the package.",
    ) +
    `<div class="jobs">${Object.entries(names)
      .map(
        ([key, name]) =>
          `<section class="card pad job"><div class="cardtop"><h3>${name}</h3>${key === "progression" ? chip("F1 · Synthetic", "ochre") : chip("F2 · Reanalysis")}</div><code>SHA-256 · ${d.reports[key]}</code><div data-job="${key}"></div>${actions(key)}</section>`,
      )
      .join("")}</div>` +
    note(
      "Recalculation confirms numerical reproducibility for this release. External validation requires an independent source and predictions frozen before unblinding. The campaign agent cannot access the evaluator through the interface.",
    ) +
    card(
      "Release criteria",
      table(
        ["Level", "Minimum evidence", "In this release"],
        [
          ["F1 · Synthetic", "Numerical test", "Disease Progression"],
          [
            "F2 · Reanalysis",
            "Reproduction of published data",
            "Six reports",
          ],
          [
            "F3 · Internally calibrated",
            "Held-out groups and approved criteria",
            "None",
          ],
          [
            "F4 · External validation",
            "Independent source and two reviews",
            "None",
          ],
        ],
      ) +
        `<p>${src("VALIDATION", "Evaluation procedure")} · ${src("CATALOG", "Data catalog")} · ${src("AUDIT", "Scientific audit")} · <a class="link" href="/v3/manifest" download="matrix-release.json">Download manifest</a></p>`,
    );
}
function renderOrigins({ campaigns }) {
  main.innerHTML = top(
    null,
    tabs.origins,
    "Computational research · Not for clinical use. The causal hypotheses remain open.",
  );
  const element = (tag, text = "", classes = "") => {
    const node = document.createElement(tag);
    node.textContent = text;
    node.className = classes;
    return node;
  };
  const guide = element(
    "p",
    "F2 denotes retrospective reanalyses. Literature denotes findings from published studies. F1 denotes synthetic tests limited to model assumptions.",
    "note",
  );
  const section = element("section");
  section.setAttribute("aria-labelledby", "origins-title");
  const heading = element("h2", "Research campaigns", "sectionhead");
  heading.id = "origins-title";
  const grid = element("div", "", "origins-grid");
  for (const campaign of campaigns) {
    const article = element("article", "", "card pad");
    const title = element("h3", campaign.question ?? campaign.pergunta);
    const identifiers = element("small", `${campaign.id} · ${campaign.qid}`);
    const hypotheses = element("ol");
    for (const hypothesis of campaign.hypotheses ?? campaign.hipoteses) {
      hypotheses.append(element("li", hypothesis));
    }
    const evidence = element("dl");
    for (const [label, value] of [
      ["Evidence level", campaign.level ?? campaign.nivel],
      ["Supporting evidence", campaign.supporting_evidence ?? campaign.favor],
      ["Contrary evidence", campaign.contrary_evidence ?? campaign.contra],
      ["Missing data", campaign.missing_evidence ?? campaign.falta],
      ["Result", campaign.result ?? campaign.resultado],
      ["Next observation", campaign.next_observation ?? campaign.proxima],
    ]) {
      evidence.append(element("dt", label), element("dd", value));
    }
    article.append(
      identifiers,
      title,
      element("h4", "Competing hypotheses"),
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

const oldRoutes = {
  anatomia: "anatomy",
  energia: "energy",
  funcao: "function",
  tecidos: "tissues",
  progressao: "progression",
  validacao: "validation",
  cientista: "scientist",
  origens: "origins",
};
async function navigate() {
  const ticket = ++seq;
  dispose?.();
  dispose = null;
  const route = location.hash.slice(1) || "anatomy";
  const name = Object.hasOwn(oldRoutes, route) ? oldRoutes[route] : route;
  if (route !== name) history.replaceState(null, "", "#" + name);
  if (!Object.hasOwn(tabs, name)) {
    location.replace("/v2" + location.hash);
    return;
  }
  const version = ["scientist", "origins", "discovery", "observatory"].includes(name) ? "4.0" : "3.0";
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
  main.innerHTML = '<div class="waiting">Checking release data…</div>';
  window.scrollTo(0, 0);
  try {
    if (name === "observatory") {
      const [{ renderObservatory }, data] = await Promise.all([
        import("./observatory.js"),
        api("observatory", false, 4),
      ]);
      if (ticket === seq) {
        document.title = "Retina Observatory · Matrix";
        dispose = renderObservatory(main, data);
      }
      return;
    }
    if (name === "discovery") {
      const report = await api("discovery", false, 4);
      if (ticket === seq) renderDiscovery(main, report);
      return;
    }
    if (name === "origins") {
      const origins = await api("origins", false, 4);
      if (ticket === seq) renderOrigins(origins);
      return;
    }
    state = await api("status");
    if (ticket !== seq) return;
    if (name === "anatomy") {
      const data = await Promise.all([
        api("report/oct"),
        api("report/oct_auto"),
      ]);
      if (ticket !== seq) return;
      await anatomy(...data, ticket);
    } else if (name === "scientist") {
      const studies = await api("studies", false, 4);
      if (ticket !== seq) return;
      main.innerHTML = top(
        null,
        tabs.scientist,
        "Computational research · Not for clinical use<br>Synthetic F1 evidence. Biological validation requires independent data.",
      );
      $("#actions").innerHTML =
        `<div class="actions">${src("SCIENTIST_V4", "Audit guide")}
         <a class="btn" href="/v4/studies" download="matrix-studies.json">${ico("download")} Export summaries</a></div>`;
      renderStudies(main, studies);
    } else {
      const pages = {
        rho: ["rho", rho],
        energy: ["energy", energy],
        function: ["erg", erg],
        tissues: ["tissue", tissue],
        progression: ["progression", progression],
        validation: [null, validation],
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
        '<div class="waiting">Could not verify this release. <button class="link">Try again</button></div>';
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
  return `<svg class="graph" viewBox="0 0 560 330" role="img" aria-label="${ylabel} vs. ${xlabel}"><text x="12" y="25">${ylabel}</text><text x="298" y="322" text-anchor="middle">${xlabel}</text>${grid}
 ${scatter ? '<path stroke="#90a5b0" stroke-dasharray="7 5" stroke-width="2" d="M62 269L524 54"/>' : ""}
 ${series.map((s) => `${scatter ? "" : `<polyline points="${s.x.map((x, j) => X(x) + "," + Y(s.y[j])).join(" ")}" fill="none" stroke="${s.color}" stroke-width="2.5" stroke-dasharray="${s.dash || ""}"/>`}${s.x.map((x, j) => `<circle cx="${X(x)}" cy="${Y(s.y[j])}" r="${scatter ? 4.7 : 2.6}" fill="${s.color}" opacity=".79"><title>${s.titles?.[j] || s.label} · ${fmt(x)} / ${fmt(s.y[j], 4)}</title></circle>`).join("")}`).join("")}</svg><div class="legend">${series.map((s) => `<span>${dot(s.color)}${s.label}</span>`).join("")}</div>`;
}
function rho(d) {
  const tr = d.panels.find(
      (p) => ["Trafficking", "Transporte", "Transport"].includes(p.name) && p.setup === "dois_basais",
    ),
    points = d.transfer_points;
  const [m0, b, a] = tr.models;
  main.innerHTML =
    top(
      "rho",
      "Rhodopsin model transfer",
      "F2 · Surface expression in HEK293T cells. Retrospective transfer from McKee to Roushar.",
    ) +
    stats([
      [
        "Test substitutions",
        tr.n,
        "variants",
        tr.positions + " positions outside training",
      ],
      ["Error for B", fmt(b.mae, 4), "log₂", "MEE and vehicle baselines"],
      ["Error for A", fmt(a.mae, 4), "log₂", "With response to YC-001"],
      [
        "Gain B − A",
        fmt(tr.gain, 4),
        "log₂",
        "95% CI for " + interval(tr.ci95),
      ],
    ]) +
    note(d.summary) +
    `<div class="pair"><div class="card pad"><div class="cardtop"><h3>Mean response by position</h3>${segments("models", ["B", "A", "M0"])}</div><div id="points"></div><p class="caption">The diagonal indicates agreement. Each point shows the mean across substitutions at the same position. Error is calculated for each substitution before averaging by position.</p></div>
 ${card(
   "Transfer test",
   `<p>${d.unit} · Relative intensity</p>${table(
     ["Model", "MAE", "95% CI", "Spearman"],
     tr.models.map((m) => [
       m.name,
       fmt(m.mae, 3),
       interval(m.ci95),
       fmt(m.spearman, 3),
     ]),
   )}<p>M0 uses the training mean. B uses the baselines and A includes the additional response.</p><p>The target was below zero for ${d.shift.train_negative} of ${d.shift.train_n} substitutions in training and only ${d.shift.test_negative} of ${d.shift.test_n} in testing.</p><p>After refitting, the gain interval was ${interval([tr.refit[0], tr.refit[2]], 4)}.</p>`,
 )}</div>` +
    card(
      "90% prediction intervals in a separate fit",
      table(
        ["Model", "Positions covered", "Coverage", "95% CI", "Width in log₂"],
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
        "<p>A position counts as covered if the interval contains all substitutions at that position. Wider intervals can improve coverage.</p>",
    ) +
    card(
      "All subsets",
      table(
        [
          "Panel",
          "Baselines",
          "Substitutions",
          "Positions",
          "MAE M0",
          "MAE B",
          "MAE A",
          "Gain",
          "95% CI",
        ],
        d.panels.map((p) => [
          (p.name === "Transporte" ? "Trafficking" : p.name).replace("_", " · "),
          p.setup === "dois_basais" ? "MEE and vehicle" : "MEE",
          p.n,
          p.positions,
          ...p.models.map((m) => fmt(m.mae, 3)),
          fmt(p.gain, 3),
          interval(p.ci95),
        ]),
      ) +
        '<p class="caption">The temperature panel uses a different outcome. Only the trafficking subset compares the two studies.</p>',
    ) +
    limits(d.limitations, src("RHO", "RHO protocol and sources"));
  const draw = (i) => {
    const model = [b, a, m0][i].name;
    $("#points").innerHTML = graph(
      [
        {
          label: "Model " + model,
          x: points.map((p) => p.observed),
          y: points.map((p) => p[model]),
          titles: points.map((p) => "Position " + p.position),
          color: "#008578",
        },
      ],
      "Observed in log₂",
      "Predicted in log₂",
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
      "Metabolic dynamics",
      "F2 · ATeam1.03 sensor fluorescence in mouse rods. Digitized means.",
    ) +
    `<div class="grid"><div class="card pad"><div class="cardtop"><h3>Transfer from WT to P23H/+</h3>${segments(
      "conditions",
      d.curves.map((c) => c.condition),
    )}</div>
 <div id="curves"></div><label><span class="rangeSteps">Time from onset <b id="time"></b></span><input id="timeRange" type="range" min="0" value="10"></label></div>
 <div class="card pad"><h3>Reading at the selected time</h3><div id="sample"></div><p>The orange curve applies the WT fit to the P23H/+ baseline. The blue reference shifts the WT mean to the same baseline.</p><p class="caption">A longer fluorescence lifetime indicates lower ATP. Data per animal are needed to calculate between-subject uncertainty.</p></div></div>` +
    section(
      "Mean error after the solution change",
      chip("Group means", "gray"),
    ) +
    card(
      "Comparison in nanoseconds",
      table(
        [
          "Condition",
          "Fit",
          "Constant baseline",
          "Unadjusted WT",
          "Aligned WT",
        ],
        d.curves.map((c) => [
          c.condition,
          fmt(c.mae_ns, 5),
          fmt(c.persistence_mae_ns, 5),
          fmt(c.wt_mae_ns, 5),
          fmt(c.aligned_wt_mae_ns, 5),
        ]),
      ) +
        "<p>The fit improves on the constant baseline. The difference from aligned WT is small and changes direction across conditions.</p>",
    ) +
    card(
      "Recovery in the supplement",
      `<p>After the solution was restored at ${fmt(r.return_min, 1)} min, the mean signal reached half recovery in <b>${fmt(r.half_recovery_min)} min</b>. Panel ${r.panel} combines ${r.slices} slices from ${r.animals} animals.</p>`,
    ) +
    limits(
      d.limitations,
      src("ENERGY", "Extraction method") +
        " · " +
        link("https://doi.org/" + d.doi, "Wögenstein et al."),
    );
  function draw(i) {
    const c = d.curves[i],
      range = $("#timeRange");
    const series = [
      ["Observed P23H/+", "observed_ns", "#008474"],
      ["Prediction", "predicted_ns", "#cb6520", "7 3"],
      ["Aligned WT", "aligned_wt_ns", "#476fce", "3 5"],
      ["Baseline", "control_ns", "#738797", "4 3"],
    ].map(([label, key, color, dash]) => ({
      label,
      color,
      dash,
      x: c.time_min,
      y: c[key],
    }));
    $("#curves").innerHTML = graph(
      series,
      "Time in minutes",
      "Fluorescence lifetime in ns",
    );
    range.max = c.time_min.length - 1;
    range.oninput = () => {
      let j = +range.value;
      $("#time").textContent = fmt(c.time_min[j]) + " min";
      $("#sample").innerHTML = table(
        ["Signal", "ns"],
        series
          .map((s) => [dot(s.color) + " " + s.label, fmt(s.y[j], 5)])
          .concat([
            [
              "Absolute error",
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
    top("erg", "Electroretinogram", "F2 · " + d.summary) +
    stats([
      [
        "a-wave annotations",
        d.markers,
        "annotations",
        d.steps + " stimulus steps",
      ],
      ["Amplitude error", fmt(d.mae_uv), "µV", "Absolute mean"],
      [
        "Timing error",
        fmt(d.mae_ms, 3),
        "ms",
        "P95 of " + fmt(d.p95_ms, 3) + " ms",
      ],
      ["Temporal resolution", fmt(d.dt_ms, 1), "ms", "Sampling interval"],
    ]) +
    note(
      "One animal recording with two channels. This result tests signal extraction. Localizing function in the 3D retina requires an independent cohort and spatial registration.",
    ) +
    card(
      "Repeats on the same channels",
      table(
        ["Reference", "MAE in µV"],
        [
          ["First repeat", fmt(d.repeat_mae_uv.first, 3)],
          ["Previous mean", fmt(d.repeat_mae_uv.mean, 3)],
          ["Zero", fmt(d.repeat_mae_uv.zero, 3)],
        ],
      ) +
        `<p>In ${d.repeats} repeats, the constant zero baseline had the lowest error. This assay uses the minimum 5–40 ms after stimulation.</p>`,
    ) +
    limits(
      d.limitations,
      src("ERG", "Method and sample file") +
        " · " +
        link(d.source, "ERGAssist"),
    );
}
function tissue(d) {
  main.innerHTML =
    top(
      "tissue",
      "Tissues and organoids",
      "F2 · Stability of RNA contrasts in human tissue and retinal organoids.",
    ) +
    card(
      "IDUA in the retinal pigment epithelium",
      table(
        [
          "Minimum nuclei",
          "Pseudocount",
          "Pairs",
          "Two-sided",
          "Paired log₂",
          "Positive omissions",
          "Negative",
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
        "<p>Contrast between the macula and temporal region. When enough pairs remain, the analysis is repeated with one donor omitted at a time.</p>",
    ) +
    note(d.summary) +
    card(
      "Sensitivity to organoid exclusion",
      table(
        [
          "Study",
          "Stage",
          "Group",
          "Gene",
          "Selection",
          "Log₂",
          "Range after omission",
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
        '<p class="caption">The extremes describe sensitivity to removing one unit. They do not estimate a confidence interval.</p>',
    ) +
    card(
      "Putative glia by stage",
      table(
        ["Study", "Stage", "Gene", "Selection", "Cells in groups", "Log₂"],
        d.glia.map((v) => [
          v.study,
          v.stage,
          v.gene,
          v.annotation,
          v.cells.join(" / "),
          v.eligible ? fmt(v.log2_ratio, 3) : "Insufficient",
        ]),
      ),
    ) +
    limits(d.limitations, src("TISSUE", "Criteria, data and analyses"));
}
function progression(d) {
  main.innerHTML =
    top("progression", "Progression in USH2A", "F1 · " + d.summary) +
    stats([
      ["Real participants", d.clinical_n, "", "Access pending"],
      ["Artificial records", d.primary.n, "complete", "Software test"],
      [
        "Splits",
        d.primary.folds.length,
        "groups",
        d.primary.folds.join(" / "),
      ],
      ["Horizon", 48, "months", "Simulated grid"],
    ]) +
    note(
      "Clinical evaluation blocked. The RUSH2A protocol requires authorized access, ethics review and verification of the point grid. Matrix does not provide individual prognoses.",
    ) +
    limits(d.limitations, src("PROGRESSION", "Criteria for real data"));
}
