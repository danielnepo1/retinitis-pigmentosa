(() => {
  "use strict";
  const { guides, eye, tasks, results, genes, studies, transcript } =
    retinaGuides;
  const keys = Object.keys(guides);
  const $ = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => [
    ...root.querySelectorAll(selector),
  ];
  const offline = document.documentElement.hasAttribute("data-portable");
  const paths = {
    down: "M5 9l7 7 7-7",
    back: "M20 12H4m7-7-7 7 7 7",
    arrow: "M4 12h16m-7-7 7 7-7 7",
    jump: "M12 4v16m-7-7 7 7 7-7",
    open: "M5 19 19 5M6 5h13v13",
    close: "M6 6l12 12M6 18 18 6",
    menu: "M3 6h18M3 12h18M3 18h18",
    save: "M6 3h12a1 1 0 0 1 1 1v17l-7-4.5L5 21V4a1 1 0 0 1 1-1z",
    clock: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 6v6l4 2",
    sound:
      "M11 4 5.5 9H2v6h3.5l5.5 5zM15 9a4.5 4.5 0 0 1 0 6m3-9a8.5 8.5 0 0 1 0 12",
    monitor:
      "M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm8 14v4m-4 0h8M10 7l5 3-5 3Z",
    link: "M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1m2 5a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1",
    print: "M6 9V3h12v6M6 17H2V9h20v8h-4M6 14h12v7H6z",
    plus: "M12 4v16M4 12h16",
  };
  const icon = (name) =>
    `<svg class="ic ic-${name}" width="20" height="20" aria-hidden="true" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg>`;
  const brand = `<a href="#home" class="wordmark" aria-label="Retina Lab home"><img alt="" src="/matrix/learn-mark.svg" width="42" height="42">Retina <span>Lab</span></a>`;
  const cover = (id) =>
    `<div class="cover cover-${id}" aria-hidden="true"></div>`;
  const btn = (label, action, image = "", className = "secondary") =>
    `<button class="${className}" data-action="${action}">${image ? icon(image) : ""}${label}</button>`;
  const listen = (label = "Listen") =>
    btn(label, "listen", "sound", "plain listen");
  const read = (key, fallback = "") => {
    try {
      return localStorage.getItem("retina-guide-" + key) ?? fallback;
    } catch {
      return fallback;
    }
  };
  const save = (key, value) => {
    try {
      localStorage.setItem("retina-guide-" + key, value);
      return true;
    } catch {
      return false;
    }
  };
  const saved = new Set(
    read("saved")
      .split(",")
      .filter((k) => keys.includes(k)),
  );
  const root = document.documentElement;
  const prefs = {
    large: read("large") === "true",
    contrast: read("contrast") === "true",
  };
  const title = {
    home: "Understanding retinitis pigmentosa",
    research: "Research",
    about: "About",
    saved: "Saved guides",
  };
  const pageId = () => location.hash.slice(1) || "home";
  let page, current, step;
  const applyPrefs = () =>
    Object.entries(prefs).forEach(([key, active]) =>
      root.classList.toggle(key, active),
    );
  applyPrefs();

  document.body.innerHTML = `
    <a href="#main" class="skip">Skip to content</a>
    <header><div class="wrap bar">
      ${brand}
      <nav aria-label="Main" id="main-nav">
        <a href="#home">Home</a>
        <div class="nav-group">
          <button class="nav-link" aria-expanded="false" aria-controls="guide-menu" data-toggle="guide-menu">Guides ${icon("down")}</button>
          <div class="dropdown" id="guide-menu" hidden>
            ${keys.map((id) => `<a href="#${id}">${guides[id].name}</a>`).join("")}
            <a href="#saved">${icon("save")}Saved guides</a>
          </div>
        </div>
        <a href="#research">Research</a>
        <a href="#about">About</a>
      </nav>
      <div class="tools">
        <button class="access" data-action="access" aria-label="Accessibility settings"><span aria-hidden="true">Aa</span><span>Accessibility</span></button>
        <a class="saved-link" href="#saved" aria-label="Saved guides">${icon("save")}</a>
        <button class="mobile-toggle" aria-expanded="false" aria-controls="main-nav" aria-label="Main menu" data-toggle="main-nav">${icon("menu")}</button>
      </div>
    </div></header>
    <main id="main" tabindex="-1"></main>
    <footer><div class="wrap foot">${brand}<p>Education and research only. A clinician can help interpret individual findings.</p><a href="#about">About Retina Lab</a></div></footer>
    <section id="print" aria-label="Consultation handout"></section>
    <dialog aria-labelledby="dialog-title"></dialog>
    <div id="status" role="status"></div>`;
  const main = $("#main"),
    modal = $("dialog");
  let toastTimer;
  function announce(label) {
    const box = $("#status");
    box.textContent = label;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => (box.textContent = ""), 3000);
  }
  function setHeader() {
    all("header [aria-current]").forEach((a) =>
      a.removeAttribute("aria-current"),
    );
    const link = keys.includes(page)
      ? $(".nav-link")
      : $(`#main-nav a[href="#${page}"]`);
    link?.setAttribute("aria-current", "page");
    $(".saved-link").classList.toggle("has-saves", saved.size > 0);
  }
  function bookmark(id) {
    return `<button class="bookmark" aria-pressed="${saved.has(id)}" aria-label="Save ${guides[id].name} guide" data-save="${id}">${icon("save")}</button>`;
  }
  function cards(ids) {
    const heading = page === "saved" ? "h2" : "h3";
    return `<div class="cards">${ids
      .map((id) => {
        const g = guides[id];
        return `<article class="card">${cover(id)}
        <div class="card-copy"><div class="meta"><span>${g.name}</span><small>${icon("clock")}${g.time} min</small></div>
          <${heading}><a href="#${id}">${g.title}</a></${heading}>
          <span class="open-guide">Open guide ${icon("arrow")}</span>
        </div>${bookmark(id)}
      </article>`;
      })
      .join("")}</div>`;
  }
  function hero() {
    const wires = {
      iris: "26,38 21,27 10,27",
      retina: "65,26 72,14 85,14",
      nerve: "82,80 87,66 97,66",
    };
    return `<section class="hero">
      <div class="wrap hero-grid">
        <div class="hero-text">
          <h1>Understanding<br> retinitis pigmentosa</h1>
          <p>Explore how RP affects vision, what genetic tests can tell you, and how to make sense of treatment research.</p>
          <div class="buttons"><a class="primary" href="#guides">Explore guides ${icon("jump")}</a>${listen("Listen to overview")}</div>
        </div>
        <div class="eye-stage" role="group" aria-label="Explore the parts of the eye">
          <img src="/matrix/learn-eye.webp" fetchpriority="high" width="1536" height="1024" alt="Illustrated cross section of an eye. Light enters on the left and reaches the retina at the back, shown in orange.">
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
            ${Object.entries(wires)
              .map(
                ([key, pts]) =>
                  `<polyline vector-effect="non-scaling-stroke" points="${pts}"/>`,
              )
              .join("")}
          </svg>
          ${Object.entries(eye)
            .map(([key, [label]]) => {
              const [x, y] = wires[key].split(" ")[0].split(",");
              return `<span class="point" style="left:${x}%;top:${y}%" aria-hidden="true"></span><button class="pin pin-${key}" data-eye="${key}" aria-haspopup="dialog">${label}${icon("plus")}</button>`;
            })
            .join("")}
        </div>
      </div></section>`;
  }
  function home() {
    return (
      hero() +
      `<section id="guides" class="wrap guides" tabindex="-1">
      <div class="section-title"><h2>Consultation guides</h2>${btn("Present in clinic", "present", "monitor", "plain")}</div>
      ${cards(keys)}
    </section>
    <aside class="bridge"><div class="wrap"><div><h2>Where does the evidence lead?</h2>
    <p>Review the studies behind each guide and explore questions scientists are still working on.</p></div>
    <a class="secondary" href="#research">Explore research ${icon("arrow")}</a></div></aside>`
    );
  }
  const source = ([id, label]) => {
    const url = id.startsWith("NCT")
      ? "https://clinicaltrials.gov/study/" + id
      : "https://pubmed.ncbi.nlm.nih.gov/" + id + "/";
    return `<a class="ref" href="${url}" target="_blank" rel="noopener noreferrer">${label} <span>${id.startsWith("NCT") ? id : "PMID " + id} ${icon("open")}</span></a>`;
  };
  const sources = (refs) =>
    `<div class="refs">${refs.map(source).join("")}</div>`;
  const choices = (kind, label, values, selected = 0) =>
    `<div class="choices" role="group" aria-label="${label}">${values.map((v, i) => `<button data-kind="${kind}" data-choice="${i}" aria-pressed="${selected === i}">${v}</button>`).join("")}</div>`;
  const interaction = (kind, label, values, content) =>
    `<section class="interaction">${choices(kind, label, values)}<div class="output" aria-live="polite" aria-atomic="true">${content(0)}</div></section>`;
  function task(i) {
    const [, heading, summary, test, question, limit] = tasks[i];
    return `<div class="scene scene-${i}">${cover("vision")}<b aria-hidden="true">42</b><span aria-hidden="true"></span></div>
      <div class="visual-copy"><h3>${heading}</h3><p>${summary}</p>
      <p class="measure"><strong>${test}</strong>${question}</p>
      <p class="small">${limit}</p></div>`;
  }
  function result(i) {
    const [, heading, text, prompt] = results[i];
    return `<h3>${heading}</h3><p>${text}</p><p class="callout"><strong>Ask at a visit</strong>${prompt}</p>`;
  }
  function gene(i) {
    const key = Object.keys(genes)[i];
    const [name, role, inheritance, ...pmids] = genes[key];
    return `<h3>${key} · ${name}</h3><p>${role}</p><p><strong>Inheritance</strong> &nbsp;${inheritance}</p>${sources(pmids.map((pmid, i) => [pmid, i ? "Inheritance evidence" : "Related publication"]))}`;
  }
  function trial(i) {
    const t = studies[i];
    return `<h3>${t.title}</h3><p class="study">${t.drug}</p>
    <dl>${[
      ["Who took part?", t.population],
      ["What was measured?", t.outcome],
      ["What changed?", t.result],
      ["What are the limits?", t.limit],
    ]
      .map(([term, desc]) => `<div><dt>${term}</dt><dd>${desc}</dd></div>`)
      .join("")}</dl>
    <details><summary>Study numbers &amp; original sources</summary><p>${t.details}</p>${sources(guides.treatment.refs.slice(i * 2, i * 2 + 2))}</details>`;
  }
  const outputs = { task, result, gene, trial };
  function micro() {
    return `<section class="lesson"><div class="eyebrow">Teaching exercise · Illustrative values</div>
    <h2>Same average, same response?</h2>
    <p>Both examples gain an average of 3 dB across 16 test points. Which meets the XIRIUS rule of at least 7 dB at five or more points?</p>
    <div class="samples">${[
      [...Array(16).fill(3)],
      [...Array(6).fill(8), ...Array(10).fill(0)],
    ]
      .map((arr, i) => {
        const n = arr.filter((v) => v >= 7).length,
          mean = arr.reduce((a, b) => a + b, 0) / arr.length;
        return `<div class="sample"><h3>Example ${i ? "B" : "A"}</h3>
      <div class="dots" aria-hidden="true">${arr.map((v) => `<b class="gain-${v}">${v ? "+" + v : 0}</b>`).join("")}</div>
      <p>${i ? "6 points gain 8 dB. 10 are unchanged." : "All 16 points gain 3 dB."}</p>
      <p hidden class="reveal">Mean +${mean} dB · ${n} of 16 reach 7 dB</p></div>`;
      })
      .join("")}</div>
    ${quiz(["Which example meets the rule?", ["A only", "B only", "Both examples"], 1, "Only B reaches the threshold at five or more points. The mean describes all points together. Neither example is a participant record."], "micro")}</section>`;
  }
  function quiz([prompt, options, correct, reason], id = "quiz") {
    return `<div class="quiz" data-correct="${correct}">
    <h3 id="${id}">${prompt}</h3>
    <div class="answers" role="group" aria-labelledby="${id}">${options.map((v, i) => `<button aria-pressed="false" data-answer="${i}">${v}</button>`).join("")}</div>
    <div class="feedback" role="status"><p hidden><strong></strong> ${reason}</p></div></div>`;
  }
  function explore(id) {
    if (id === "vision")
      return `<h2>Three ways we use vision</h2><p>Choose a task to see what an eye exam can tell us.</p>
      ${interaction(
        "task",
        "Visual task",
        tasks.map((x) => x[0]),
        task,
      )}
      <p class="small">The ring points to part of the scene. The illustration does not simulate anyone’s sight.</p>`;
    if (id === "genetics")
      return `<h2>What could the report mean?</h2><p>Choose an example result. No personal information is needed.</p>
      ${interaction(
        "result",
        "Example result",
        results.map((x) => x[0]),
        result,
      )}
      <h2>What does the gene do?</h2>
      ${interaction("gene", "Example gene", Object.keys(genes), gene)}
      <details><summary>How inheritance works</summary>
        <p><strong>Autosomal dominant.</strong> A disease-causing change in one copy of a gene can be enough to cause disease.</p>
        <p><strong>Autosomal recessive.</strong> Disease usually requires a disease-causing change in each of the two copies of a gene.</p>
        <p><strong>X-linked.</strong> The gene is on the X chromosome. The way symptoms appear can vary widely.</p>
        <p>A family history with no known cases cannot rule out inherited disease.</p></details>`;
    return `<h2>Look inside two trials</h2><p>Each trial asked a different question. These treatments have not been compared here against each other.</p>
      ${interaction(
        "trial",
        "Select study by gene",
        studies.map((s) => s.label),
        trial,
      )}${micro()}`;
  }
  function guide(id) {
    const g = guides[id],
      next = keys[(keys.indexOf(id) + 1) % keys.length];
    return `<div class="wrap article">
      <div class="breadcrumb"><a href="#guides">${icon("back")} All guides</a>
        <div class="buttons">${btn("Present", "present", "monitor", "plain")}${btn("Share & print", "share", "link", "plain")}${bookmark(id)}</div>
      </div>
      <div class="lead">
        <div><div class="meta"><span>${g.name}</span><small>${icon("clock")}${g.time} min</small></div>
          <h1>${g.title}</h1><p>${g.answer}</p>${listen("Listen to summary")}
        </div>${cover(id)}
      </div>
      <div class="guide-body"><div>
        ${explore(id)}
        <section class="lesson"><div class="eyebrow">Check your understanding</div>${quiz(g.check)}</section>
      </div><aside>
        <div class="takeaway"><h2>Key takeaway</h2><p>${g.takeaway}</p>
          <strong>Ask at your visit</strong><p>${g.ask}</p>
          ${btn("Print handout", "print", "print")}</div>
        <section class="case-evidence"><h2>Behind the evidence</h2><p>${g.evidence}</p>${sources(g.refs)}</section>
      </aside></div>
      <a href="#${next}" class="next"><span>Next guide</span>${guides[next].title} ${icon("arrow")}</a>
      </div>`;
  }
  function handout(id) {
    const g = guides[id];
    const points = {
      vision: tasks.map(([name, , info, test]) => [name + " · " + test, info]),
      genetics: results.map(([name, , info]) => [name, info]),
      treatment: studies.map((t) => [t.label + " · " + t.title, t.brief]),
    };
    return `<div class="sheet-mast">${brand}<span>${g.name} · English edition 1.0</span></div>
      <h2>${g.title}</h2><p>${g.answer}</p>
      ${points[id].map(([key, info]) => `<p><strong>${key}</strong><br>${info}</p>`).join("")}
      <h3>What to remember</h3><p>${g.takeaway}</p>
      <h3>A question for my visit</h3><p>${g.ask}</p>
      <hr><p>Sources · ${g.refs.map(([ref]) => (ref.startsWith("NCT") ? ref : "PMID " + ref)).join(" · ")}</p>
      <p>Educational examples only. Ask a qualified clinician about individual findings.</p>`;
  }
  function research() {
    const github =
      "https://github.com/danielnepo1/retinitis-pigmentosa/blob/07ef285e38dac997a8b67c0f36888fb19b643c18/";
    return `<div class="wrap prose"><div class="eyebrow">Research</div><h1>Trace the evidence</h1>
      <p class="intro">Read the human studies behind each guide or explore the lab’s open questions. Published trial findings and our own computational work are presented separately.</p>
      <h2>Published human evidence</h2>
      ${keys
        .map(
          (
            k,
          ) => `<details><summary>${guides[k].name}</summary><p>${guides[k].evidence}</p>${sources(guides[k].refs)}
      <a class="plain" href="#${k}">Open this guide ${icon("arrow")}</a></details>`,
        )
        .join("")}
      <h2>Questions from the lab</h2>
      <h3>Does less RNA mean fewer cells?</h3>
      <p>A weaker signal in a retina sample could reflect fewer cells, less RNA in each cell or differences in how cells were collected. The published mouse data we reanalyzed lack matched independent cell counts. This question remains open (D02). The separate analysis within captured cell types (D03) is retrospective and exploratory. It is not an independent test.</p>
      <div class="buttons"><a class="secondary" href="${offline ? github + "docs/discovery/CYCLE2.md" : "#discovery"}">Explore Discovery ${icon("arrow")}</a>
      <a class="plain" href="${github}docs/discovery/COMPOSITION.md" target="_blank" rel="noreferrer">Read the protocol ${icon("open")}</a></div>
      <h3>Why might cones lose function after rods?</h3>
      <p>Explore competing explanations, including changes in energy supply, oxidative stress and inflammation. Model predictions require independent tests before they can inform human care.</p>
      <div class="buttons"><a class="secondary" href="${offline ? github + "docs/origins/QUESTIONS.md" : "#origins"}">Causal investigation ${icon("arrow")}</a>
      ${offline ? "" : `<a class="plain" href="#anatomy">Open Matrix ${icon("open")}</a>`}</div>
    </div>`;
  }
  function about() {
    return `<div class="wrap prose"><div class="eyebrow">About</div><h1>One question at a time</h1>
      <p class="intro">Retina Lab helps families, clinicians and researchers discuss retinitis pigmentosa (RP), a group of inherited conditions affecting the light-sensitive retina at the back of the eye.</p>
      <h2>Using the guides</h2>
      <p>Choose a question, listen to a short summary or try a worked example. Use Present during a visit. Print a one-page summary to take home. Researchers can trace findings to their original publications.</p>
      <h2>What we know and what we don’t</h2>
      <p>These guides are for education. They do not diagnose disease, predict individual outcomes or recommend treatment. Eyes and scenes are schematic illustrations. The examples use fictional scenarios, separate from published group results.</p>
      <p>English consultation edition 1.0 is a pilot. The guides have not been validated with participants. See <a href="#research">Research</a> for sources and limitations.</p>
      <h2>Accessibility and privacy</h2>
      <p>Use Accessibility to enlarge text or increase contrast. Short, synthetic English recordings include transcripts. The guides ask for no personal or medical information. Only display preferences and saved guide names are stored in this browser when available. Clear them below on a shared device.</p>
      ${btn("Clear local preferences and saved guides", "clear")}
      <details><summary>Credits and licenses</summary><p>Original research library by Daniel Monteiro Bittencourt Nepomuceno. Original text is licensed under CC BY-NC-SA 4.0. Project code uses PolyForm Noncommercial 1.0.0. Third-party material retains its own terms.</p>
      <p>AI-generated educational illustrations. Local narration with Kokoro-82M, stock American English voice. Inter and Source Serif 4 use the SIL Open Font License. QR Code Generator by Kazuhiko Arase uses the MIT license.</p>
      <a href="https://github.com/danielnepo1/retinitis-pigmentosa" rel="noreferrer" target="_blank">Project repository</a></details>
      <a class="primary" href="#guides">Explore guides ${icon("arrow")}</a></div>`;
  }
  function savedPage() {
    return `<div class="wrap guides"><h1>Saved guides</h1>
      <p>${saved.size ? "These bookmarks are kept on this browser." : "Use the bookmark on a guide to save it on this device."}</p>
      ${cards([...saved])}<a href="#guides" class="secondary">All guides ${icon("arrow")}</a></div>`;
  }
  function display() {
    const route = pageId();
    const previous = page;
    page = route === "guides" ? "home" : route;
    if (!Object.hasOwn(guides, page) && !Object.hasOwn(title, page))
      page = "home";
    current = Object.hasOwn(guides, page) ? page : null;
    modal.close();
    closeMenus();
    document.title =
      (current ? guides[current].title : title[page]) + " · Retina Lab";
    if (!(page === "home" && previous === "home")) {
      main.innerHTML = current
        ? guide(page)
        : { home, research, about, saved: savedPage }[page]();
    }
    $("#print").innerHTML = current ? handout(page) : "";
    setHeader();
    if (route === "guides") {
      $("#guides").focus({ preventScroll: true });
      $("#guides").scrollIntoView();
    } else {
      if (previous) main.focus({ preventScroll: true });
      window.scrollTo(0, 0);
    }
  }
  function dialog(label, content, type = "") {
    modal.className = type;
    modal.innerHTML = `<div class="dialog-head"><h2 id="dialog-title" tabindex="-1">${label}</h2>
        <button class="dismiss" data-action="dismiss" aria-label="Close">${icon("close")}</button></div>${content}`;
    if (!modal.open) modal.showModal();
    modal.scrollTop = 0;
    $("#dialog-title").focus({ preventScroll: true });
  }
  function access() {
    dialog(
      "Accessibility",
      `<p>Choose what makes this page easier to read.</p>
      ${[
        ["large", "Larger text"],
        ["contrast", "High contrast"],
      ]
        .map(
          ([k, v]) =>
            `<button role="switch" data-pref="${k}" aria-checked="${prefs[k]}">${v}<span></span></button>`,
        )
        .join("")}
      <p class="small">Use your browser zoom for more sizes. These choices stay on this device.</p>
      ${btn("Done", "dismiss", "", "primary")}`,
    );
  }
  function playAudio() {
    const id = current || "home";
    dialog(
      id === "home" ? "Listen to overview" : guides[id].name,
      `<audio controls preload="metadata" aria-label="English narration" src="${retinaGuides.audio?.[id] ?? `/matrix/learn-${id}.mp3`}"></audio>
      <p role="status" class="audio-message small"></p><h3>Transcript</h3><p>${transcript[id]}</p>`,
    );
    const audio = $("audio", modal);
    audio.play().catch(() => {
      if (audio.isConnected && modal.open)
        $(".audio-message").textContent =
          "If audio is unavailable, the full transcript is below.";
    });
  }
  modal.addEventListener("close", () => {
    if (!modal.open) {
      $("audio", modal)?.pause();
      modal.replaceChildren();
    }
  });
  modal.addEventListener("click", (e) => {
    if (e.target === modal) {
      const r = modal.getBoundingClientRect();
      if (
        e.clientX < r.left ||
        e.clientX > r.right ||
        e.clientY < r.top ||
        e.clientY > r.bottom
      )
        modal.close();
    }
  });
  function present(id, index) {
    if (!id) {
      dialog(
        "Present in clinic",
        `<p>Choose a guide for a short, large-print discussion.</p>
      <div class="picker">${keys.map((key) => `<button data-show="${key}">${cover(key)}<span>${guides[key].title}</span>${icon("arrow")}</button>`).join("")}</div>`,
      );
      return;
    }
    const g = guides[id];
    const points = {
      vision: tasks.map(([name, , info]) => [name, info]),
      genetics: results.map(([name, , info]) => [name, info]),
      treatment: studies.map((t) => [t.label + " · " + t.title, t.brief]),
    }[id];
    step = index;
    const last = step === 2;
    const content = [
      `${cover(id)}<h3>${g.case}</h3>`,
      `${points.map(([a, b]) => `<p><strong>${a}</strong> ${b}</p>`).join("")}`,
      `<h3>${g.takeaway}</h3><p><strong>Ask at a visit</strong> ${g.ask}</p>`,
    ][step];
    dialog(
      `${g.name} · ${step + 1} of 3`,
      `<div class="slide" data-id="${id}">${content}</div>
      <div class="slide-actions">${step ? btn("Back", "prev", "back") : btn("Exit", "dismiss")}
      ${last ? `<a href="#${id}" class="primary" data-action="dismiss">Open guide ${icon("arrow")}</a>` : btn("Next " + icon("arrow"), "next", "", "primary")}</div>`,
      "presentation",
    );
  }
  async function share() {
    if (offline) {
      dialog(
        "Share this guide",
        `<p>This portable copy works offline. Print the handout or use your print menu to save it as a PDF.</p>${btn("Print handout", "print", "print", "primary")}`,
      );
      return;
    }
    const link = new URL(location.pathname, location.origin);
    link.hash = current;
    dialog(
      "Share & print",
      `<p>The link opens the guide with its original examples. It includes no personal information.</p>
      <div id="qr"></div><input aria-label="Guide link" readonly>
      <div class="buttons">${btn("Copy link", "copy", "link", "primary")}${btn("Print handout", "print", "print")}</div>
      <p class="small" role="status" id="copy-note">Private previews require access to the same account. For others, use the printed handout or save it as a PDF.</p>`,
    );
    $("input", modal).value = link.href;
    const qr = $("#qr");
    try {
      if (typeof qrcode === "undefined")
        await new Promise((resolve, reject) => {
          const script = document.createElement("script");
          script.onload = resolve;
          script.onerror = reject;
          script.src = "/matrix/learn-qr.js";
          document.head.append(script);
        });
      const encoder = qrcode(0, "M");
      encoder.addData(link.href);
      encoder.make();
      qr.innerHTML = encoder.createSvgTag({
        cellSize: 4,
        scalable: true,
        title: "QR code for this guide",
      });
    } catch {
      qr.textContent = "QR code unavailable. Use the link below.";
    }
  }
  async function copy() {
    const field = $("input", modal),
      note = $("#copy-note");
    try {
      await navigator.clipboard.writeText(field.value);
      note.textContent = "Link copied. Preview access is still required.";
    } catch {
      field.focus();
      field.select();
      note.textContent = "Link selected. Use your device’s Copy command.";
    }
  }
  function closeMenus() {
    all("[data-toggle]").forEach((b) => {
      b.setAttribute("aria-expanded", "false");
      if (b.dataset.toggle === "main-nav")
        $("#main-nav").classList.remove("visible");
      else $("#guide-menu").hidden = true;
    });
  }
  function toggleMenu(b) {
    const visible = b.getAttribute("aria-expanded") !== "true";
    const mobile = b.dataset.toggle === "main-nav";
    if (mobile) closeMenus();
    b.setAttribute("aria-expanded", String(visible));
    if (mobile) {
      $("#main-nav").classList.toggle("visible", visible);
      if (visible) $("#main-nav a").focus();
    } else $("#guide-menu").hidden = !visible;
  }
  function toggleSave(b) {
    const id = b.dataset.save;
    if (saved.has(id)) saved.delete(id);
    else saved.add(id);
    const stored = save("saved", [...saved].join(","));
    b.setAttribute("aria-pressed", String(saved.has(id)));
    announce(
      (saved.has(id) ? "Guide saved" : "Bookmark removed") +
        (stored ? "" : " for this visit only"),
    );
    if (page === "saved") {
      main.innerHTML = savedPage();
      ($(".bookmark", main) || $("a", main)).focus();
    }
    setHeader();
  }
  function move(direction) {
    const slide = $(".slide", modal);
    if (slide && step + direction >= 0 && step + direction <= 2)
      present(slide.dataset.id, step + direction);
  }
  function clear() {
    saved.clear();
    save("saved", "");
    for (const key of Object.keys(prefs)) {
      prefs[key] = false;
      save(key, "false");
    }
    applyPrefs();
    setHeader();
    announce("Saved guides and reading settings cleared");
  }
  const actions = {
    listen: playAudio,
    access,
    share,
    copy,
    clear,
    dismiss: () => modal.close(),
    present: () => present(current, 0),
    prev: () => move(-1),
    next: () => move(1),
    print: () => {
      modal.close();
      window.print();
    },
  };
  document.addEventListener("click", (e) => {
    const b = e.target.closest("button, a");
    if (!e.target.closest("#main-nav") && !e.target.closest(".mobile-toggle"))
      closeMenus();
    if (!b) return;
    const d = b.dataset;
    if (b.tagName === "A") {
      closeMenus();
      if (b.classList.contains("skip")) {
        e.preventDefault();
        main.focus();
      } else if (b.hash === location.hash && !b.target) {
        e.preventDefault();
        display();
      }
    }
    if (d.toggle) toggleMenu(b);
    if (d.action) actions[d.action]();
    if (d.eye) {
      const [name, text] = eye[d.eye];
      dialog(
        name,
        `<p>${text}</p><div class="small">Illustration for learning · Not to scale</div><a class="primary" href="#vision">Explore everyday vision ${icon("arrow")}</a>`,
      );
    }
    if (d.save) toggleSave(b);
    if (d.pref) {
      prefs[d.pref] = !prefs[d.pref];
      save(d.pref, String(prefs[d.pref]));
      b.setAttribute("aria-checked", String(prefs[d.pref]));
      applyPrefs();
    }
    if (d.show) present(d.show, 0);
    if (d.kind) {
      all("button", b.parentElement).forEach((el) =>
        el.setAttribute("aria-pressed", String(el === b)),
      );
      $(".output", b.closest(".interaction")).innerHTML = outputs[d.kind](
        Number(d.choice),
      );
    }
    if (d.answer !== undefined) {
      const q = b.closest(".quiz");
      all("button", q).forEach((el) =>
        el.setAttribute("aria-pressed", String(el === b)),
      );
      $(".feedback strong", q).textContent =
        q.dataset.correct === d.answer ? "That’s right." : "Take another look.";
      $(".feedback p", q).hidden = false;
      all(".reveal", q.closest(".lesson")).forEach((el) => (el.hidden = false));
    }
  });
  document.addEventListener("keydown", (e) => {
    if (modal.open) {
      if (e.key === "ArrowRight") move(1);
      if (e.key === "ArrowLeft") move(-1);
    } else if (e.key === "Escape") {
      const owner =
        $('.mobile-toggle[aria-expanded="true"]') ||
        $('.nav-link[aria-expanded="true"]');
      closeMenus();
      owner?.focus();
    }
  });
  document.addEventListener("focusin", (e) => {
    if (!e.target.closest("nav,.mobile-toggle")) closeMenus();
  });
  window.addEventListener("hashchange", display);
  display();
})();
