// The live view and offline edition use the same aggregate-only reader.
const esc = (s) => String(s).replace(/[&<>"']/g, c =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
const num = (x, digits = 3) => x == null ? "Unavailable" : x.toFixed(digits).replace("-", "−");
const sign = x => (x > 0 ? "+" : "") + num(x);
const uniq = xs => [...new Set(xs)];
const symbol = (name, d) => `<svg viewBox="0 0 24 24" aria-hidden="true" class="oi ${name}"><path d="${d}"/></svg>`;
const arrow = symbol("arrow","M5 12h14m-6-6 6 6-6 6");
const external = symbol("external","M6 18 18 6M7 6h11v11");
const lens = symbol("lens","M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0ZM15 15l5 5");
const icons = {
  Atlas: "M2 12Q12-4 22 12Q12 28 2 12ZM16 12a4 4 0 1 0-8 0 4 4 0 1 0 8 0",
  Mechanisms: "M4 5h6v5H4zM14 14h6v5h-6zM7 10v7h7M16 4a3 3 0 1 0 .01 0M16 10v4",
  Expression: "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z",
  Compare: "M4 4v16h6V4zM14 8v12h6V8z",
  "Virtual lab": "M8 3h8M10 3v7L4 19q-.8 2 2 2h12q2.8 0 2-2l-6-9V3M7 15h10",
  Studies: "M5 3h14v18H5zM9 8h6M9 12h6M9 16h3",
};
const badge = level => {
  const [color, label] = ({
    F1: ["sim","F1 · Simulation"], F2: ["calc","F2 · Derived"],
    Literature: ["pub","Published study"], Review: ["other","Review"],
    Protocol: ["other","Plan only"], Art: ["art","Illustration"],
  })[level];
  return `<span class="ob-tag ${color}"><i></i>${label}</span>`;
};
const action = (key, val, html, cls = "", pressed = null) =>
  `<button type="button" class="${cls}" data-${key}="${esc(val)}"${pressed === null ? "" : ` aria-pressed="${pressed}"`}>${html}</button>`;
const link = (url, name) => `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(name)}${external}</a>`;
const select = (key, label, choices, active) => `<label class="ob-select">${esc(label)}
  <select data-select="${key}">${choices.map(([value, text]) =>
    `<option value="${esc(value)}"${active === value ? " selected" : ""}>${esc(text)}</option>`
  ).join("")}</select></label>`;
const details = (label, body, open = false) =>
  `<details ${open ? "open" : ""}><summary>${label}</summary><div class="ob-detail">${body}</div></details>`;
const fields = pairs => `<dl>${pairs.map(([key, val]) =>
  `<div><dt>${esc(key)}</dt><dd>${esc(val)}</dd></div>`).join("")}</dl>`;
const table = (headers, rows) => `<div class="ob-table" tabindex="0"><table><thead><tr>
  ${headers.map(h=>`<th scope="col">${esc(h)}</th>`).join("")}</tr></thead><tbody>
  ${rows.map(row=>`<tr>${row.map((c,i)=>i ? `<td>${c}</td>` : `<th scope="row">${c}</th>`).join("")}</tr>`).join("")}
  </tbody></table></div>`;
const names = {B:"Rods", C:"Cones", G:"Microglia", E:"Pigment epithelium", U:"Müller glia",
  bipolar:"Bipolar cells", ganglion:"Ganglion cells", er:"Endoplasmic reticulum", retina:"Retina"};
const aliases = {RHO:"Rhodopsin", GNAT2:"Cone transducin α", GNAT1:"Rod transducin α",
  NXNL1:"RdCVF & RdCVFL", NFE2L2:"NRF2", BSG:"Basigin / BSG1", SLC2A1:"GLUT1",
  CNGA3:"Cone channel α", PDE6C:"Cone phosphodiesterase", PDE6B:"Rod phosphodiesterase β",
  IDUA:"α-L-iduronidase", GSDMD:"Gasdermin D", MTOR:"mTOR", IL1B:"IL-1β"};
const preferred = {GNAT2:"OBS-D03-1", CNGA3:"OBS-D03-1", PDE6C:"OBS-D03-1", RHO:"RHO-PAIRS",
  TREM2:"TREM-RNA", NXNL1:"FUEL", PDE6B:"D03", NFE2L2:"NRF2", RPGR:"RPGR", PROX1:"PROX1",
  IDUA:"IDUA", RPE65:"RPE65", VHL:"VHL", GNAT1:"REWIRE", BSG:"FUEL", SLC2A1:"FUEL",
  CEBPD:"RD10", EGR1:"RD10", ELFN1:"REWIRE", TXNIP:"PIG", MTOR:"MTOR", CNGA1:"D03", PDE6A:"D03",
  B:"P23H", C:"OBS-D03-1", E:"IDUA-RPE", U:"PROX1", G:"TREM-LOSS", bipolar:"REWIRE",
  ganglion:"PIONEER", outer:"RESIDUAL", inner:"PIG", membrane:"FUEL", nucleus:"RD10",
  synapse:"REWIRE", mitochondria:"OXYGEN", er:"RHO-PAIRS", retina:"D01"};
const rules = { primary:"Primary", alternate:"Alternate", agreement:"Agreement",
  strict:"Strict QC", veto:"Opposing veto", without_primary_rods:"Exclude rod calls",
  without_primary_rods_or_mixed:"Exclude rod + mixed"};
const tissues = ["retina","E","B","C","G","U","bipolar","ganglion"];
const organelles = ["outer","inner","cilium","er","membrane","mitochondria","nucleus","lysosome","synapse"];
const layers = {
  "Pigment epithelium":["E"], "Photoreceptor segments":["outer","inner","cilium"],
  "Outer nuclear layer":["B","C"], "Outer plexiform layer":["synapse","bipolar"],
  "Inner nuclear layer":["U","bipolar"], "Ganglion cell layer":["ganglion"]
};

// Original, dimensionless drawing. All colors encode identities, never expression.
function sectionArt(active) {
  const stack = (n, draw) => Array.from({length:n}, (_,i)=>draw(i)).join("");
  const rods = stack(12, i => {
    const cone = [2,6,10].includes(i);
    const y = [0,6,3,12,4,9][i%6];
    const color = cone ? "gold" : "jade";
    const h = cone ? 138 : 153 + y;
    return `<g transform="translate(${27+i*31} 0)" opacity="${cone || active!=='C' ? 1 : .69}">
      <path d="M-2 ${h} q-7 18 0 43 L0 ${214+y}m-8 -4 8 -4 8 4" fill="none" stroke="url(#${color})" stroke-width="4"/>
      <path d="M-3 ${h+14} Q-17 ${h+2} -8 ${h-10} Q0 ${h-18} 8 ${h-10} Q16 ${h+3} 3 ${h+14}Z" fill="url(#${color})"/>
      <ellipse cy="${h}" rx="6" ry="8" fill="#163d50" opacity=".75"/>
      <path d="M0 ${h-11}V100" fill="none" stroke="${cone?"#f6b169":"#56bdb8"}" stroke-width="3"/>
      <rect x="-9" y="${cone?95:108+y/3}" width="18" height="27" rx="8" fill="url(#${color})"/>
      ${stack(4,j=>`<path stroke="#144958" opacity=".55" stroke-linecap="round" stroke-width="1.8" d="M${-5+3.3*j} ${cone?101:114+y/3}q-1 6 0 13"/>`)}
      <path d="M0 82V115" stroke="${cone?"#fcc884":"#56bdb8"}" stroke-width="3"/>
      ${cone?`<path d="M-11 91 Q-5 38 0 38 Q5 38 11 91 Q1 95-11 91" fill="url(#gold)"/>`
        :`<rect x="-6" y="${29+y/3}" width="12" height="74" rx="6" fill="url(#jade)"/>`}
      ${stack(cone?10:16,j=>{ const w=cone ? 2+j*.84 : 5.5;
        return `<path d="M${-w} ${cone?48+j*4.5:36+y/3+j*4.2}h${2*w}" stroke="#082e40" stroke-width="1.7" opacity=".52"/>`;})}
      <path d="M0 ${209+y}l-10 5q-4 4 6 4h13q6-2-1-6z" fill="url(#${color})"/>
      </g>`;
  });
  return `<svg class="ob-section" viewBox="0 0 400 394" role="img" aria-label="Schematic retinal cross-section. Pigment epithelium at top, segmented rods and cones, glia, bipolar and ganglion cells below.">
    <defs>
      ${[["jade","#1a787e","#9bf2d9","#359f9c"],["gold","#a25c31","#ffe0a0","#f79463"],
        ["lilac","#665e99","#e4b9ef","#a490d7"],["ice","#306d97","#a0d9f3","#5e98ca"]].map(([id,a,b,c])=>
        `<linearGradient id="${id}"><stop stop-color="${a}"/><stop offset=".45" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>`).join("")}
      <radialGradient id="ob-aura"><stop stop-color="#225269"/><stop offset="1" stop-color="#0b2b3c"/></radialGradient>
    </defs>
    <rect width="400" height="394" fill="url(#ob-aura)"/>
    ${[24,130,200,235,297,344].map(y=>`<path d="M0 ${y}h398" stroke="#cbf5fe" opacity=".16" stroke-dasharray="3 4"/>`).join("")}
    ${stack(10,i=>`<g transform="translate(${i*40} 0)">
      <path d="M1 2h38v21l-5 9-3-9-6 12-6-10-3 10-6-12-5 9-4-9z" fill="#406a7c" stroke="#81aabb" stroke-width=".7"/>
      <ellipse cx="19" cy="13" rx="10" ry="5.5" fill="#142f45"/>
      ${stack(5,j=>`<circle fill="#163445" cx="${4+j*7}" cy="${4+(j%2)*15}" r="1.7"/>`)}
      </g>`)}
    ${stack(3,i=>`<path d="M${74+i*124} 117q-10 52 0 100t-1 87q-3 53-15 78h34q-19-17-11-85q14-20 0-60t-1-120" fill="#6fc299" opacity=".52"/>`)}
    ${rods}
    ${stack(6,i=>`<g transform="translate(${44+62*i} ${i%2*9})">
      <path d="M0 265v-30l-19-14m19 14 17-13m-17 41v48m-21 15q6-8 21-15l17 9m-17-9 1 15" fill="none" stroke="#ac99d7" stroke-width="3" stroke-linecap="round"/>
      <ellipse cy="260" rx="15" ry="19" fill="url(#lilac)"/><circle cy="261" r="8" fill="#3a4269"/>
      <circle cy="261" r="3" fill="#625883"/></g>`)}
    ${stack(4,i=>`<g transform="translate(${43+96*i} 353)">
      <path d="M0 2Q-5-30-40-36m18 5-5-13m26 42q15-37 46-35M23-31l9-15M4-8l-4-23M0 9Q2 38 80 34H400" fill="none" stroke="#75b6de" stroke-width="3"/>
      <ellipse rx="23" ry="17" fill="url(#ice)"/><ellipse rx="12" ry="10" fill="#214966"/></g>`)}
    <path d="M105 197l-36-23m14 9-1-20m22 35 26-22 23-1m-23 1 3-13m-28 34 32 10 9 15m-42-25-31 25-12-4m22-5 5 18" fill="none" stroke="#efa5a0" stroke-width="3" stroke-linecap="round"/>
    <ellipse cx="104" cy="198" rx="13" ry="8" fill="#f5a29c"/><ellipse cx="102" cy="197" rx="7" ry="4" fill="#984f65"/>
    </svg>`;
}

function plate(part) {
  const positions = [["E",84,5],["B",38,18],["C",53,33],["G",26,50],["U",82,60],["bipolar",73,69],["ganglion",59,90]];
  return `<div class="ob-plate">
    <div class="ob-plate-top">
      <svg viewBox="0 0 76 52" aria-label="Eye cross-section, retina highlighted" role="img">
      <path d="M51 32 72 48" stroke="#88aab6" stroke-width="7"/><path d="M15 10C24-4 55 0 57 24S24 56 15 40Q-1 26 15 10" stroke="#a8c7cf" stroke-width="2" fill="#285064"/>
      <path d="M41 6Q67 23 41 44" stroke="#ffbf86" stroke-width="4" fill="none"/>
      <ellipse cx="22" cy="25" rx="6" ry="13" fill="#90d7d7"/><path d="M15 11v9M15 39v-9" stroke="#50a09e" stroke-width="3"/></svg>
      ${action("part","retina","Eye <b>›</b> Retina","ob-eye")}<span>Layer view</span>
    </div><div class="ob-cross">
      ${sectionArt(part)}
      <div class="ob-labels">${positions.map(([id,sx,y])=>{
        return `<div class="ob-anno" style="top:${y}%;--lead:${(100-sx)*2.35}%">
          ${action("part",id,names[id],"",id===part)}</div>`;
      }).join("")}</div></div>
    <div class="ob-plate-foot">${badge("Art")}<span>Original SVG · 400 × 394 units · no spatial scale</span></div></div>`;
}

export function renderObservatory(main, data) {
  const {analysis: run, measurements: m, evidence, hypotheses, structures, sources} = data;
  const lookup = (rows, key) => Object.fromEntries(rows.map(r=>[r[key],r]));
  const papers = lookup(sources.papers,"pmid"), items = lookup(evidence,"id"), hs = lookup(hypotheses,"id");
  const label = key => names[key] || structures[key]?.label || key;
  const pages = Object.keys(icons);
  const root = document.createElement("div");
  root.className = "ob";
  main.replaceChildren(root);
  let tab = "Atlas", part = "C", gene = "GNAT2", focus = "OBS-D03-1", hyp = "H3";
  let left = "D03", right = "OBS-D03-1", rule = "primary", dataset = "mouse", issue = "mixed";
  let humanGene = "";
  let experiment = "D03", variant = "A164V", weight = 50, scenario = 2, time = "RPE65";
  let demonstration = "weights";
  let filter = "All", query = "", graphNode = "cause", sublayer = "";
  let observer;
  const related = () => evidence.filter(r=>gene ? r.genes.includes(gene) :
    sublayer ? r.anatomy.some(a=>layers[sublayer].includes(a)) : part==="retina" || r.anatomy.includes(part));
  const refButton = pmid => {
    const p = papers[pmid];
    return action("cite",pmid,(p ? `${esc(p.authors[0])} · ${esc(p.publication_date.slice(0,4))}` : pmid)+arrow,"ob-ref");
  };
  const refs = ids => `<div class="ob-refs">${uniq(ids).map(refButton).join("")}</div>`;
  const trace = value => {
    if (/^https:\/\//.test(value)) return link(value,value.replace(/^https:\/\//,""));
    if (/^GSE\d+$/.test(value)) return link("https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc="+value,value);
    if (/^EGAS\d+$/.test(value)) return link("https://ega-archive.org/studies/"+value,value+" · metadata");
    if (/^NCT\d+$/.test(value)) return link("https://clinicaltrials.gov/study/"+value,value);
    if (value.startsWith("retina_discovery/observatory")) return action("json","analysis","Analysis JSON ↓","ob-ref");
    if (!/^[\w./-]+:\d+$/.test(value)) return esc(value);
    const [path,line] = value.split(":");
    return link(`https://github.com/danielnepo1/retinitis-pigmentosa/blob/${data.base}/${path}#L${line}`,value);
  };
  const traceList = list => `<div class="ob-traces">${list.map(trace).join("")}</div>`;
  const record = r => `<div class="ob-flex">${badge(r.level)} <small>${esc(r.id)} · ${esc(r.design)}</small></div>
    <h2>${esc(r.question)}</h2><p class="ob-result">${esc(r.result)}</p>${refs(r.refs)}
    ${fields([["Context",[r.species,r.genotype,r.stage].join(" · ")],["Anatomy",r.anatomy.map(label).join(" · ")],
      ["Method",r.method],["Unit",r.independent_unit],["Sample",r.n],["Controls",r.controls],
      ["Scale",r.measure],["Uncertainty",r.uncertainty],["Transformation",r.transforms],
      ["Limit",r.limits],["Source location",r.location],["Review",r.review]])}
    ${traceList(r.links)}<div class="ob-flex">${r.hypotheses.map(id=>action("hyp",id,id+" · test "+arrow,"ob-chip")).join("")}
      ${action("focus",r.id,"Explore in atlas "+arrow,"ob-chip")}</div>`;
  const publication = id => {
    const p = papers[id], t = sources.registry;
    const matches = evidence.filter(r=>r.refs.includes(id));
    return `<small>${p ? (p.origin==="share"?"Shared conversation":"Context study") + " · PubMed" : "ClinicalTrials.gov"}</small>
      <h2>${esc(p?.title || t.official_title)}</h2>
      ${p ? `<p>${esc(p.authors.join(", "))}</p><p><strong>${esc(p.journal)} · ${esc(p.publication_date)}</strong></p>
        <div class="ob-refs">${link(p.url,"PMID "+id)}${link("https://doi.org/"+p.doi,p.doi)}
        ${p.pmcid?link("https://pmc.ncbi.nlm.nih.gov/articles/"+p.pmcid+"/",p.pmcid):""}</div>
        ${fields([["Access",p.access],["Publication",p.publication_types.join(" · ")],["Rights",p.license],
          ["Checked",sources.retrieved_utc+" UTC"],["Abstract SHA-256",p.abstract_utf8_sha256]])}
        <h3>Earlier library matches</h3>${p.matches.length?traceList(p.matches):"<p>No PMID match in the four checked indexes.</p>"}` :
        `${link(t.source_url,t.nct_id)}${fields([["Record",t.last_update_post_date],["Status",t.overall_status],
          ["Posted results",t.has_posted_results?"Yes":"No"],["Primary",t.outcomes[0].measure]])}`}
      <h3>Linked findings</h3>${list(matches)}`;
  };
  const list = rows => `<div class="ob-list">${rows.map(r=>action("record", r.id,
    `<span>${badge(r.level)}<small>${esc(r.genotype)} · ${esc(r.stage)}</small><strong>${esc(r.question)}</strong></span>${arrow}`
  )).join("") || "<p>No matching findings. Try a gene, study identifier or species.</p>"}</div>`;
  function plateControls() {
    return `<div class="ob-controls">
      ${select("layer","Layer",[["","Select layer"],...Object.keys(layers).map(x=>[x,x])],sublayer)}
      ${select("part","Cell or structure",[["","Select structure"],...tissues.concat(organelles).map(x=>[x,label(x)])],sublayer?"":part)}
    </div>`;
  }
  function subject() {
    const r=items[focus], h=hs[hyp], group=related();
    const more=group.filter(x=>x.id!==focus);
    const molecules = uniq(group.flatMap(x=>x.genes));
    const short = {C:"Cone", B:"Rod", G:"Microglia", E:"RPE", U:"Müller glia"};
    const compartment = r.anatomy.find(x=>organelles.includes(x));
    const path = ["Retina",sublayer,short[part]||label(part),compartment ? label(compartment) : "",gene].filter(Boolean);
    const hint = gene ? (aliases[gene]||r.pathway) : r.pathway;
    const next = {
      IDUA:["Activity in a coding construct may mask a splicing defect. Healthy regional RNA does not locate the injury.",
        "Compare correctly spliced transcript, active enzyme and accumulated substrate in matched retinal cells and pigment epithelium. Substrate clearance without restored native response would separate biochemical correction from function."],
      "IDUA-RPE":["Changing the nucleus threshold also changes which donors are included.",
        "Use the same paired donors in both regions, assess retinal carryover and measure substrate and enzyme activity independently of nuclear RNA."],
      "TREM-RNA":["A change in the cells reaching the assay could shift the average without a new state in individual microglia.",
        "Compare the same identified myeloid populations in intact tissue. Measure debris clearance, loss of viable targets and later cone responses separately."],
      "TREM-LOSS":["Global deficiency can change the cells that enter the retina as well as the resident cells.",
        "Separate the contribution of resident and recruited cells at matched rod injury. Track clearance of debris separately from uptake of viable cells."],
      FUEL:["Glucose uptake and redox defense may come from distinct NXNL1 products. Total RNA cannot distinguish them.",
        "Resolve RdCVF and RdCVFL independently. Compare cone carbon use, oxidative damage, survival and native response under matched rod loss."],
      RPGR:["An early difference may reflect functional improvement without slowing later loss.",
        "Measure native sensitivity and structural loss over repeated visits with a concurrent comparator. Estimate the early difference and subsequent rate separately."],
      RPE65:["An early mobility improvement can coexist with continued photoreceptor loss.",
        "Track retinal sensitivity, mobility and structural changes in the same regions and people. Later treated groups alone cannot identify the untreated slope."]
    }[r.id];
    return `<div class="ob-split">
    <div class="ob-left">${plate(tissues.includes(part)?part:"")}
      ${plateControls()}
      <p class="ob-caption">Select a label to explore linked evidence. Diagram based on the ${trace("manifests/discovery/atlas.csv:1")}. Layers are simplified. Links indicate context, not measured positions.</p>
    </div>
    <section class="ob-box ob-subject" tabindex="-1">
      ${action("diagram","back","Back to diagram","ob-inline")}
      <div class="ob-crumb">${uniq(path).map(esc).join(" <b>›</b> ")}</div>
      <div class="ob-flex ob-between"><h2>${esc(gene||sublayer||label(part))}</h2>
      <span class="ob-sub">${esc(hint)}</span></div>
      ${!gene && !sublayer ? `<p>${esc(structures[part].description)}</p>` : ""}
      <div class="ob-flex">${badge(r.level)}<small>${esc(r.species)} · ${esc(r.genotype)} · ${esc(r.stage)}</small></div>
      <h3>${r.id==="OBS-D03-1"?"Does the RNA pattern depend on which cells count as cones?":esc(r.question)}</h3>
      <p class="ob-result">${r.id==="OBS-D03-1"?"Gnat2 shifted more negatively than either comparison gene in all eight selections. The order of the two comparison genes reversed when we included cells labeled as cones by one rule and mixed by the other.":esc(r.result)}</p>
      ${r.id==="OBS-D03-1" ? mini() : ""}
      <div class="ob-refs">${r.refs.map(refButton).join("")}${action("record",focus,"Methods & source "+arrow,"ob-ref")}</div>
      <div class="ob-warn"><strong>Interpretation limit</strong><p>${esc(r.limits)}</p></div>
      <div class="ob-flex">${action("hyp",hyp,`${hyp} · Mechanism & test ${arrow}`,"ob-primary")}
      ${action("compare",focus,"Compare studies","ob-chip")}</div>
      ${details("Alternative explanation",next ? `<p>${esc(next[0])}</p>${refs(r.refs)}` :
        `<p>${esc(h.alternative)}</p><p>${esc(h.counter)}</p>${refs(h.pmids)}`)}
      ${details("What is missing and how to test it",next ? `<p>Proposed comparison · ${esc(next[1])}</p>${refs(r.refs)}` :
        `<p>${esc(h.identifiable)}</p><p>${esc(h.experiment)}</p><strong>What would challenge it</strong><p>${esc(h.refutation)}</p>`)}
      ${more.length? details("Related findings · "+more.length,list(more)):""}
    </section></div>
    <section class="ob-box ob-context"><h3>Connected pathways and genes</h3>
      <p>Follow a pathway to its study, or select a gene to change the evidence above. Uppercase symbols link species for search. A link can indicate a model gene or an alternative explanation.</p>
      <div class="ob-flex">${molecules.map(g=>action("gene",g,esc(g),"ob-chip",g===gene)).join("")}</div>
      <div class="ob-pathways">${group.map(x=>action("record",x.id,`<small>${esc(x.pathway)} · ${x.id}</small><b>${esc(x.question)}</b>${arrow}`)).join("")}</div>
    </section>`;
  }
  function mini() {
    return `<div class="ob-mini"><div class="ob-flex ob-between"><strong>Cnga3 − Pde6c</strong><small>log₂ shift · rd10 vs WT</small></div>
    ${[false,true].map(mixed=>{
      const row = run.d03.rows.filter(r=>r.added.includes("mixed")===mixed).map(x=>x.CP);
      return `<div class="ob-line"><span>${mixed?"With":"Without"} mixed</span>
        <div class="ob-axis">${row.map(v=>`<i style="left:${50+v*280}%" class="${mixed?"neg":"pos"}"></i>`).join("")}</div>
        <b>${sign(Math.min(...row))} to ${sign(Math.max(...row))}</b></div>`;
    }).join("")}
    <p>Four overlapping selections per row. The same two mice per arm. Center line marks zero.</p>
    ${action("experiment","D03","Change the comparator "+arrow,"ob-inline")}</div>`;
  }

  function mechanisms() {
    const h = hs[hyp];
    const nodes = {cause:"Proposed cause", mediator:"Mediator", molecular:"Molecular outcome",
      cellular:"Cellular outcome", functional:"Functional outcome", alternative:"Rival pathway", confounders:"Possible confounders"};
    const order=hyp==="H3"?["cause","cellular","mediator","molecular","functional"]:Object.keys(nodes).slice(0,5);
    const node = id => action("node",id,`<small>${nodes[id]}</small>${esc([h[id]].flat().join(" · "))}`,
      `ob-node node-${id}`,id===graphNode);
    const connections=h.edges.filter(e=>e.includes(graphNode));
    return `<div class="ob-flex">${hypotheses.map((x,i)=>action("hyp",x.id,x.id+" · "+["Rhodopsin","Cone survival","Capture bias","Residual function","Recovery"][i],"ob-chip",x.id===hyp)).join("")}</div>
      <div class="ob-split"><div class="ob-box"><small>Proposed causal graph · select a node</small>
        <h2>${esc(h.title)}</h2><div class="ob-dag">
        <svg class="ob-edges" aria-hidden="true"></svg>
        <div class="ob-chain">${order.map(node).join("")}</div>
        <div class="ob-side">${node("confounders")}${node("alternative")}</div></div>
        <div class="ob-edges-text">${connections.map(([a,b])=>`<p>${nodes[a]} → ${nodes[b]}</p>`).join("")}</div>
        <p class="ob-caption">Arrows are proposals. Dashed paths describe rivals and potential confounding. No mediation effect was estimated.</p>
        ${details("All directed edges",h.edges.map(([a,b])=>`<p>${nodes[a]} → ${nodes[b]}</p>`).join(""))}
        </div>
        <div class="ob-box"><small>${hyp} · Falsifiable hypothesis</small><h2>${esc(h.question)}</h2>
        <h3>Prediction</h3><p>${esc(h.prediction)}</p>
        <h3>Supporting evidence</h3><p>${esc(h.support)}</p>
        <div class="ob-warn"><strong>Counterevidence and alternatives</strong><p>${esc(h.counter)}</p></div>
        <h3>Knowledge gap</h3><p>${esc(h.identifiable)}</p>
        <h3>Discriminating experiment</h3><p>${esc(h.experiment)}</p>
        ${hyp==="H3" ? action("experiment","H3","Test two simulated explanations "+arrow,"ob-primary") : ""}
        <h3>What would refute it</h3><p>${esc(h.refutation)}</p>
        ${refs(h.pmids)}${details("Source locations",traceList(h.sources))}
        ${details("Evidence for this campaign",list(evidence.filter(r=>r.hypotheses.includes(hyp))))}
      </div></div>`;
  }
  function drawGraph() {
    const graph=root.querySelector(".ob-dag");
    if (!graph) return;
    const {left,top,width}=graph.getBoundingClientRect();
    const rect=id=>graph.querySelector(".node-"+id).getBoundingClientRect();
    graph.querySelector("svg").innerHTML=`<defs>
      ${["teal","gray"].map((c,i)=>`<marker id="ob-${c}" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="${i?"#827399":"#087b73"}"/></marker>`).join("")}</defs>`+
      hs[hyp].edges.map(([a,b],i)=>{
        const x=rect(a), y=rect(b);
        const side=["alternative","confounders"].includes(a)||b==="alternative";
        const skip=!side && y.top-x.bottom>50;
        let d;
        if(side) {
          const forward=x.left<y.left, from=(forward?x.right:x.left)-left, to=(forward?y.left:y.right)-left;
          const y1=x.top-top+x.height*.5, y2=y.top-top+y.height*(.36+.12*(i%3));
          const mid=(from+to)/2+(i%3-1)*width*.023;
          d=`M${from} ${y1} H${mid} V${y2} H${to}`;
        } else if(skip) {
          d=`M${x.left-left} ${x.top-top+x.height/2} H${3+4*(i%2)} V${y.top-top+y.height/2} H${y.left-left}`;
        } else {
          d=`M${x.left-left+x.width/2} ${x.bottom-top} V${y.top-top}`;
        }
        return `<path d="${d}" stroke="${side?"#827399":"#087b73"}" fill="none" stroke-width="${[a,b].includes(graphNode)?2:1.3}"
          opacity="${[a,b].includes(graphNode)?1:.65}" stroke-dasharray="${side?"4 3":"none"}" marker-end="url(#ob-${side?"gray":"teal"})"/>`;
      }).join("");
  }

  function expression() {
    const sel=m.selections[rule];
    const mode=[["mouse","Mouse · log₂ shift"],["human","Human · CPM"],["regional","RPE · paired regions"]];
    const menu=`<div class="ob-flex">${mode.map(([id,t])=>action("dataset",id,t,"ob-chip",id===dataset)).join("")}</div>`;
    if(dataset==="human"){
      const symbols=uniq(m.human.map(r=>r.gene)).sort();
      const target=humanGene || (symbols.includes(gene)?gene:"NXNL1");
      const out=m.human.filter(r=>r.gene===target);
      return menu+`<div class="ob-box"><div class="ob-between ob-flex"><h2>Healthy human retina</h2>
        ${select("human","Gene",symbols.map(g=>[g,g]),target)}</div>
        <p>Median donor counts per million (CPM), combined regions. Bars encode log₁₀(1 + CPM), scaled to the largest visible median. Numbers are untransformed. Donor quartiles describe spread.</p>
        ${!humanGene&&!symbols.includes(gene)&&gene?`<div class="ob-warn">${esc(gene)} has no entry in the selected human table. Showing NXNL1 as an example.</div>`:""}
        ${action("gene",target,"Explore "+esc(target)+" in the atlas "+arrow,"ob-inline")}
        <div class="ob-split">${["GSE137537","GSE148077"].map((geo,i)=>
          `<div><h3>${trace(geo)}</h3>${refButton(i?"32555229":"31653841")}
          ${out.filter(r=>r.geo===geo).map(r=>`<div class="ob-measure">
            <div class="ob-between ob-flex"><strong>${esc(r.cell)}</strong><b>${num(r.median,2)} CPM</b></div>
            <div class="ob-meter"><i style="width:${100*Math.log1p(r.median)/(Math.max(...out.map(x=>Math.log1p(x.median)))||1)}%"></i></div>
            <small>Q1–Q3 ${num(r.low,2)}–${num(r.high,2)} · detected in ${r.detected}/${r.n} donors ·
            ${link(`https://github.com/danielnepo1/retinitis-pigmentosa/blob/${data.base}/gene-expression/expression.csv#L${r.line}`,"row "+r.line)}</small></div>`).join("")}</div>`).join("")}</div>
          <p>Selected panel only. No donor matching across studies, isoform resolution, spatial registration or disease effect. A zero median does not imply absence.</p>${list([items["HUMAN-RNA"],items.HRCA])}</div>`;
    }
    if(dataset==="regional")return menu+`<div class="ob-box"><h2>IDUA in healthy pigment epithelium</h2>
      <p>Median paired log₂[(submacular CPM + 1)/(peripheral CPM + 1)]. The rule changes which donors qualify.</p>
      ${table(["Minimum nuclei","Donor pairs","Contrast"],m.idua.map(r=>[r.floor,r.pairs,sign(r.difference)]))}
      ${list([items["IDUA-RPE"],items.IDUA])}</div>`;
    return menu+`<div class="ob-split"><section class="ob-box">${badge("F2")}
      <h2>Relative RNA by cell class</h2>
      <p>P21 rd10 minus WT, log₂ RNA fraction. Each of two mice per group has equal weight. Each row below uses the same mice.</p>
      ${select("rule","Classification",Object.entries(rules),rule)}
      <div class="ob-heat">${["rod","cone"].map((k,i)=>{
        const values=sel[k].genes;
        return `<div><h3>${i?"Cones":"Rods"}</h3>${(i?["Gnat2","Cnga3","Pde6c"]:["Gnat1","Cnga1","Pde6a"]).map(g=>{
          const v=values?.[g];
          return action("gene",g.toUpperCase(),`<span>${g}</span><strong>${v==null?"No coverage":sign(v)}</strong>
            <i style="background:${v==null?"#edf0f2":v<0?"#4389cf":"#ed9958"};opacity:${v==null?1:Math.min(.55,Math.abs(v)/3)}"></i>`,"ob-tile");
        }).join("")}</div>`;
      }).join("")}</div>
      <p class="ob-caption">Blue indicates lower RNA, amber higher. Color intensity scales with |shift| up to 1.65. Gray marks unavailable estimates. Dissociated cells have no tissue coordinates.</p>
      ${refs(items.D03.refs)}${traceList(items.D03.links)}</section>
      <section class="ob-box"><h2>The ranking changes</h2><p>D is the rod panel minus the cone panel. S compares Gnat2 with the geometric mean of Cnga3 and Pde6c. Both are in log₂ units.</p>
        ${table(["Selection","D","Cone S"],Object.entries(rules).map(([k,title])=>[action("rule",k,esc(title),"ob-inline",k===rule),sign(m.selections[k].rod_minus_cone),sign(m.selections[k].cone.S)]))}
        <div class="ob-warn">A coverage failure has no estimate. Marker rules, free RNA and doublets can change membership.</div>
        ${action("experiment","D03","Test comparator weights "+arrow,"ob-primary")}</section></div>`;
  }
  const disagreements = {
    mixed:["Cone classification","D03","OBS-D03-1","Rod versus cone ranking and within-cone selectivity answer different questions. The same four mice underlie both."],
    rho:["Trafficking vs function","RHO-PAIRS","P23H","Greater delivery can coexist with dysfunction. The host and variant change across assays."],
    immune:["Myeloid roles","TREM-LOSS","ENGULF","Removing a cell population and losing a regulatory receptor perturb distinct processes. Timing, viable targets and clearance of debris matter."],
    reuse:["RNA reuse","TREM-RNA","D03","The myeloid RNA analysis and cone reanalysis use the same cohort. Distinct questions do not create new study animals."],
    fuel:["Isoforms","FUEL","HUMAN-RNA","The human atlases reverse the median cell-class ranking. Total NXNL1 RNA cannot test the specific RdCVF protein mechanism."],
    subtype:["Subtype mixtures","OBS-D04-1","OBS-D03-1","Reference profiles can span the comparator variation separately. They do not calibrate disease or jointly fit all three genes."],
    oxygen:["Energy vs redox","DUAL","OXYGEN","Both pathways could contribute. No common randomized decomposition identifies their shares."],
    species:["rd10 vs rd1","RD10","RD1","Different developmental windows and dissociation designs preclude combining expression shifts."],
    circuit:["Native vs downstream","RESIDUAL","REWIRE","A circuit response may persist through rewiring even without restoration of native rod signaling."],
    assisted:["Assisted vs native","PIONEER","RPE65","Goggle-assisted sensitivity and a mobility endpoint in eligible RPE65 disease are different outcomes."],
    glia:["Regeneration vs graft","PROX1","GRAFT","Glial fate, protection of existing cells and survival of a graft each require different tests."],
    lysosome:["Tissue vs enzyme","IDUA","IDUA-RPE","Neither a healthy nuclear transcript nor a leukocyte assay localizes injury to one cell type."],
  };
  function compare() {
    const choices=evidence.map(r=>[r.id,`${r.id} · ${r.genotype} · ${r.stage}`]);
    const a=items[left],b=items[right];
    const reused=uniq([...a.refs,...a.links].filter(v=>b.refs.includes(v)||b.links.includes(v)));
    return `<div class="ob-box"><small>Contradictions and competing explanations</small>
      <h2>Compare two findings</h2><div class="ob-flex">${Object.entries(disagreements).map(([k,[t]])=>action("issue",k,t,"ob-chip",k===issue)).join("")}</div>
      <div class="ob-warn">${issue?esc(disagreements[issue][3]):"Compare designs and units before interpreting an apparent conflict. No common effect estimate is implied."}
      <p>${reused.length?`Shared references · ${reused.map(esc).join(", ")}. Check sample reuse.`:"Distinct citations alone cannot establish independence."}</p></div>
      <div class="ob-compare">${[a,b].map((r,i)=>`<section>${select(i?"right":"left",i?"Finding B":"Finding A",choices,r.id)}
        ${badge(r.level)}<h3>${esc(r.question)}</h3><p>${esc(r.result)}</p>
        ${fields([["Species",r.species],["Genotype",r.genotype],["Stage",r.stage],["Position",r.anatomy.map(label).join(" · ")],
          ["Assay",r.method],["Unit",r.independent_unit],["Sample",r.n],["Control",r.controls],["Scale",r.measure],["Limits",r.limits]])}
        ${refs(r.refs)}${action("record",r.id,"Open full record "+arrow,"ob-inline")}</section>`).join("")}</div></div>`;
  }

  function weightOutput() {
    const w=weight/100;
    const calc=r=>r.GC*w+r.GP*(1-w);
    const values=run.d03.rows.map(calc);
    return `<p>Gnat2 − [${weight}% Cnga3 + ${100-weight}% Pde6c] across the log₂ shifts</p>
    <h3>${sign(Math.min(...values))} to ${sign(Math.max(...values))} log₂</h3>
    ${table(["Primary categories added","Weighted gap","Cnga3 − Pde6c","D"],run.d03.rows.map(r=>[
      r.added.join(" + ")||"Shared calls only",sign(calc(r)),sign(r.CP),sign(r.D)]))}
    <p>D uses a fixed alternate rod panel in this comparison. Overlapping subsets provide sensitivity checks only.</p>`;
  }
  function virtualLab() {
    const menu=`<div class="ob-flex">${[["D03","Comparator weights"],["H3","Same RNA, different causes"],["D02","Capture bias"],["D01","Transfer error"],
      ["RHO","Rhodopsin"],["time","Time & function"]].map(([id,t])=>action("experiment",id,t,"ob-chip",experiment===id)).join("")}</div>`;
    let body;
    if(experiment==="D03") {
      const s=run.d04.spans;
      body=`<section class="ob-box">${badge("F2")}<h2>Does the comparator matter?</h2>
        <p>Change the weight of Cnga3. The other weight goes to Pde6c. This reuses P21 mouse data from D03-E4.</p>
        <label class="ob-slider">Cnga3 weight <output id="weight-now">${weight}%</output>
          <input type="range" min="0" max="100" value="${weight}" data-weight></label>
        <div id="weight-result">${weightOutput()}</div>${traceList(items["OBS-D03-1"].links)}</section>
        <section class="ob-box"><h2>What could erase the sign?</h2>
        ${mini()}<p>Opposing errors in the gene shifts can first erase a comparator sign at ${num(run.d03.tipping.comparator_sign,5)} log₂ per gene. A tie involving Gnat2 first becomes possible at ${num(run.d03.tipping.all_weights,5)} across all weights. These are mathematical limits, with no assay calibration.</p>
        <h3>Can fixed composition explain the range?</h3>
        ${table(["Ratio","2 regions","4 strata","Span needed"],["CP","GC","GP"].map((k,i)=>[
          ["Cnga3/Pde6c","Gnat2/Cnga3","Gnat2/Pde6c"][i],num(s[k].regions,4),num(s[k].strata,4),num(s[k].common_baseline_span_needed,4)]))}
        <p>Log₂ ratio spans, allowing separate weights for each contrast and a common baseline. Only the first ratio fits the four control profiles. A stricter pooled model fails one nested comparison. Neither model identifies disease biology.</p>
        ${list([items["OBS-D04-1"]])}
        ${action("experiment","H3","Try a synthetic counterexample "+arrow,"ob-primary")}</section>`;
    } else if(experiment==="H3") {
      const d=data.design, s=d.scenarios[demonstration], a=s.pools.shared, b=s.pools.expanded;
      const display=(key,name)=>[name,sign(a[key].CP),sign(b[key].CP)];
      const explanation={
        weights:"Only the share of each subtype changes across the two selections. Every synthetic unit in the model arm has half as much G as its reference.",
        hidden:"Subtype shares stay equal. Capture favors units with lower G within each subtype. Missed units carry more G, so the intact mean is unchanged.",
        identity:"Both arms use the same reference. All predicted and simulated shifts should be zero."
      };
      body=`<section class="ob-box">${badge("F1")}<h2>Could two mechanisms give the same RNA data?</h2>
        <p>Two invented cone subtypes, eight units each. The first pool contains four, the expanded pool adds four. The other eight are missed. G, C and P represent Gnat2, Cnga3 and Pde6c in arbitrary units.</p>
        ${select("demonstration","Simulated model",[["weights","Subtype weights"],["hidden","Within-subtype selection"],["identity","No change"]],demonstration)}
        <p>${explanation[demonstration]}</p>
        <h3>Recovered units per subtype</h3>
        ${table(["Subtype","First","Expanded"],["A","B"].map((label,i)=>[label,a.recovered[i],b.recovered[i]]))}
        <p>All reference pools have equal shares. The synthetic census includes captured units. This construction has no independent validation, observed animals or estimated errors.</p>
        ${action("hyp","H3","Read the proposed measurement plan "+arrow,"ob-primary")}</section>
        <section class="ob-box">${badge("F1")}<h2>Change in C/P</h2>
        <p>Log₂ ratios against reference. Predict with intact means and recovered shares. Check against the separately calculated captured values. Then give both captured subtypes equal weight.</p>
        ${table(["Contrast","First","Expanded"],[display("predicted","Predicted"),display("simulated","Simulated capture"),display("common","Equal weights")])}
        ${fields([["G/P · expanded at equal weights",sign(b.common.GP)],["Absolute G · intact log₂ shift",sign(s.census.absolute_G)]])}
        <div class="ob-warn"><strong>Why the intact measurement matters</strong>
        <p>The two non-null models have identical pooled shifts in all three genes. Even after standardization, G/P agrees between models. The intact G measurement separates them.</p></div>
        ${action("json","design","Design and results JSON ↓","ob-inline")}</section>`;
    } else if(experiment==="D02") {
      const d=run.d02, x=d.scenarios[scenario];
      const band=v=>`[${num(v[0],4)}, ${num(v[1],4)}] · ${v[0]<=0&&v[1]>=0?"zero possible":"excludes zero"}`;
      body=`<section class="ob-box">${badge("F1")}<h2>Two assays can share a bias</h2>
      <p>Synthetic readings H = −1 and X = −0.625. R is a per-class residual, B is bias, U is the within-stratum component. λ describes bias shared by the second channel.</p>
      <p>${esc(d.model)}</p><p>Each reading has a ±${d.error} log₂ error bound. Mixture may contribute ±${d.mixture_radius}.</p>
      ${select("scenario","Synthetic assumptions",d.scenarios.map((v,i)=>[i,`λ ≤ ${num(v.lambda_max)} · offset ≤ ${num(v.offset,5)}`]),scenario)}
      ${fields([["R · log₂",band(x.R)],["U · log₂",band(x.U)]])}
      </section><section class="ob-box"><h2>Biological D02 stays blocked</h2><p>${esc(d.limits)}</p>
      <h3>Negative controls</h3>${fields([["Null R",band(d.controls.null_R)],["Pure bias R",band(d.controls.pure_bias_R)]])}
      <p>Measure intact regional cell numbers, absolute transcripts by subtype and recovery independently. The ±1/16 assumption is on H after subtraction. Separate errors in counts and bulk would widen it.</p>${action("hyp","H3","See the measurement design "+arrow,"ob-primary")}${list([items[d.id]])}</section>`;
    } else if(experiment==="D01") {
      const p=m.prediction;
      body=`<section class="ob-box">${badge("F2")}<h2>Transfer failed against zero</h2>
        <p>Bulk rod minus cone RNA · log₂ shift. P23H P18 observed ${sign(p.observed)}, nominal library interval [${p.observed_ci.map(x=>sign(x)).join(", ")}].</p>
        ${table(["Forecast","Predicted","Absolute error"],[["rd10 P24",sign(p.prediction),num(p.error)],["Half shift",sign(p.prediction/2),num(p.attenuated_error)],["Zero","0",num(p.reference_error)]])}
        <p>Gain over zero ${sign(p.gain)}. The cross-model prediction was refuted. Age and genotype are confounded.</p>${traceList(items.D01.links)}</section>
        <section class="ob-box">${record(items.D01)}</section>`;
    } else if(experiment==="RHO") {
      const v=m.rho.find(x=>x.id===variant);
      body=`<section class="ob-box">${badge("F2")}<h2>Trafficking versus yeast signal</h2>
        ${select("variant","Human substitution",m.rho.map(x=>[x.id,x.id]),variant)}
        ${fields([["Trafficking T",num(v.trafficking)],["Light vs WT",num(v.light)],["Dark a.u.",num(v.dark)]])}
        <svg class="ob-scatter" viewBox="0 0 340 246" role="img" aria-label="Trafficking versus relative response. Highlighted substitution ${variant}">
        <path d="M42 12V209H325" stroke="#688192" fill="none"/>
        ${(()=>{const X=Math.max(...m.rho.map(x=>x.trafficking),1),Y=Math.max(...m.rho.map(x=>x.light),1);
          const x=v=>42+270*v/X, y=v=>204-184*v/Y;
          return `<path d="M${x(.7)} 10V209M42 ${y(.7)}H320" stroke="#667e8d" stroke-dasharray="4 4"/>
          <g font-size="11" fill="#506b77"><text x="12" y="21">${num(Y,1)}</text><text x="14" y="${y(.7)}">0.7</text><text x="21" y="209">0</text><text x="${x(.7)-8}" y="224">0.7</text><text x="300" y="224">${num(X,1)}</text><text x="137" y="241">Trafficking T</text></g>
          ${[...m.rho.filter(r=>r!==v),v].map(r=>`<circle cx="${x(r.trafficking)}" cy="${y(r.light)}" r="${v===r?6:3.3}" fill="${v===r?"#d05c2d":"#08796f"}" opacity=".85"><title>${r.id} · ${num(r.light)}</title></circle>`).join("")}`;
        })()}</svg><p class="ob-caption">Vertical axis · yeast light response relative to WT. Historical 0.70 guides are descriptive. The dark reporter uses a different scale.</p></section>
        <section class="ob-box">${record(items["RHO-PAIRS"])}</section>`;
    } else {
      const original = time==="RPE65";
      body=`<section class="ob-box">${badge(original?"Literature":"F2")}<h2>${original?"Mobility after gene therapy":"Optomotor acuity by age"}</h2>
      ${select("time","Study design",[["RPE65","Human · longitudinal trial"],["PROX1","Mouse · unlinked age summaries"]],time)}
      ${original?`<p>Mean bilateral MLMT change in light levels. Follow-up counts years from injection. At year 1 the control group was still untreated.</p>
        ${table(["Arm","Year","Change"],[...items.RPE65.visits,...items["RPE65-FU"].visits].map(x=>[esc(x.arm),x.year,sign(x.change)]))}
        <p>One trial with crossover. No untreated trajectory after one year. Neither a slope nor an irreversibility threshold can be read from these means.</p>${refs(items["RPE65-FU"].refs)}`:
        `<p>Anti-Prox1 minus control, threshold in the spreadsheet scale. No mouse-level longitudinal linkage.</p>
          ${table(["Postnatal day","Difference"],m.prox1.map(x=>[x.age,num(x.difference,4)]))}`}</section>
      <section class="ob-box">${record(items[original?"RPE65-FU":"PROX1"])}</section>`;
    }
    return menu+`<div class="ob-split">${body}</div>`;
  }

  function studies() {
    const groups = ["All","Shared","F2","F1","Protocol","Literature","Review"];
    return `<div class="ob-box"><div class="ob-between ob-flex"><h2>Evidence register</h2>
      ${action("json","atlas","Export records ↓","ob-chip")}</div>
      <p>${sources.papers.length} papers and one trial record. The ${data.shared.linked_pmids.length} shared citations were checked against PubMed. Counts of papers and findings do not count independent samples.</p>
      <div class="ob-flex">${groups.map(k=>action("filter",k,k,"ob-chip",filter===k)).join("")}</div>
      <label class="ob-search">${lens}<input type="search" data-query placeholder="Search gene, mechanism, PMID or author" aria-label="Search studies" value="${esc(query)}"></label>
      <div id="ob-results">${hits()}</div></div>`;
  }
  function hits() {
    const rows=evidence.filter(r=>{
      const cited=r.refs.map(id=>papers[id]).filter(Boolean);
      const included=filter==="All"||r.level===filter||filter==="Shared"&&cited.some(x=>x.origin==="share");
      return included && [r.id,r.question,r.species,r.genotype,r.stage,r.pathway,r.result,r.limits,
        ...r.genes,...r.genes.map(g=>aliases[g]),...r.anatomy.map(label),...r.refs,...r.links,
        ...cited.flatMap(p=>[p.doi,p.pmcid,p.title,...p.authors])].join(" ").toLowerCase().includes(query.trim().toLowerCase());
    });
    return `<p aria-live="polite">${rows.length} findings · ${uniq(rows.flatMap(r=>r.refs)).length} source records</p>${list(rows)}`;
  }
  const drawing=()=>({Atlas:subject,Mechanisms:mechanisms,Expression:expression,Compare:compare,
    "Virtual lab":virtualLab,Studies:studies})[tab]();
  function render() {
    observer?.disconnect();
    root.innerHTML=`<div class="ob-heading"><div><h1>Retina Observatory</h1>
      <p>Trace a retinal structure or gene to its evidence and the next experiment.</p></div>
      <form class="ob-search" data-find>${lens}
      <input type="search" aria-label="Find gene or structure" placeholder="Find gene or structure" list="ob-terms" required autocomplete="off">
      <datalist id="ob-terms">${[...data.genes,...tissues.concat(organelles).map(label),...Object.values(aliases)].map(t=>`<option value="${esc(t)}"></option>`).join("")}</datalist>
      <button aria-label="Search atlas">${arrow}</button></form></div>
      <div class="ob-tabs" role="group" aria-label="Observatory views">${pages.map(t=>action("tab",t,symbol("view",icons[t])+t,"",tab===t)).join("")}</div>
      ${tab==="Atlas"?`<div class="ob-quick"><small>Explore</small>${["GNAT2","RHO","NXNL1","TREM2","PROX1","IDUA","RPE65"].map(g=>action("gene",g,g,"ob-chip",gene===g)).join("")}
      ${select("gene","Gene",[["","All genes"],...data.genes.map(g=>[g,g])],gene)}</div>`:""}
      <div class="ob-view">${drawing()}</div>
      <div class="ob-key">${["Literature","F2","F1","Art","Protocol"].map(badge).join("")}
      ${action("json","atlas","Evidence JSON ↓","ob-inline")}</div>
      ${details("Scope, provenance and blocked tests",`<p>Owner research edition · base ${data.base.slice(0,12)}. External literature retains its original design. No project participants or F3/F4 evaluation. Illustrations are conceptual. Symbols are cross-species search keys and may include contextual pathway leads.</p>
       <p>G4 ambient audit and G6 replication remain blocked. D01 direct transfer was refuted. Biological D02, OCT-980 response matrix and Chen S02 remain blocked.</p>
       <p>Sources checked ${sources.retrieved_utc}. All ${data.shared.linked_pmids.length} citations in the visible public conversation were imported. It was a targeted selection. Abstract-only records are labeled. No private history or raw data are included.</p>
       ${traceList(["docs/discovery/CYCLE4_PREREG.md:3","docs/discovery/CYCLE3.md:33","manifests/discovery/atlas.csv:1"])}
       <p>Observatory receipt SHA-256 · ${data.receipt}</p>`)}
      <dialog class="ob-dialog" aria-label="Evidence details"><div class="ob-dialog-top"><strong>Evidence record</strong>
      <button data-close aria-label="Close details">Close ×</button></div><div id="ob-body"></div></dialog>`;
    if(tab==="Mechanisms"){
      drawGraph();
      observer=new ResizeObserver(drawGraph);
      observer.observe(root.querySelector(".ob-dag"));
    }
  }
  function pick(key, value) {
    humanGene="";
    if(key==="focus"){
      const r=items[value];
      focus=r.id; gene=""; sublayer=""; part=r.anatomy[0];
    } else {
      sublayer=key==="layer"?value:"";
      gene=key==="gene"?value:"";
      part=key==="part" ? value : sublayer ? layers[sublayer][0] : "retina";
      const rows=related();
      const r=rows.find(x=>x.id===preferred[gene||part]) || rows[0];
      focus=r.id;
      if(gene) part=r.anatomy[0];
    }
    hyp=items[focus].hypotheses[0]; graphNode="cause"; tab="Atlas";
  }
  function open(content) {
    const dialog=root.querySelector("dialog");
    root.querySelector("#ob-body").innerHTML=content;
    if(!dialog.open)dialog.showModal();
    dialog.scrollTop=0;
    dialog.querySelector("button").focus();
  }
  function handle(key, val) {
    const old=tab, wasDialog=root.querySelector("dialog").open;
    if(key==="close"){root.querySelector("dialog").close();return;}
    if(key==="record"){open(record(items[val]));return;}
    if(key==="cite"){open(publication(val));return;}
    if(key==="diagram"){
      root.querySelector(".ob-left button").focus({preventScroll:true});
      root.scrollIntoView({block:"start"});return;
    }
    if(key==="json"){
      const a=document.createElement("a");
      a.href=URL.createObjectURL(new Blob([JSON.stringify(val==="analysis"?run:val==="design"?data.design:data,null,2)],{type:"application/json"}));
      a.download="retina-"+val+".json";a.click();
      setTimeout(()=>URL.revokeObjectURL(a.href),1000);return;
    }
    if(wasDialog)root.querySelector("dialog").close();
    if(key==="tab") tab=val;
    if(["part","gene","layer","focus"].includes(key))pick(val?key:"part",val||"retina");
    if(key==="hyp"){tab="Mechanisms";hyp=val;graphNode="cause";}
    if(key==="node")graphNode=val;
    if(key==="dataset")dataset=val;
    if(key==="rule")rule=val;
    if(key==="human")humanGene=val;
    if(key==="issue"){issue=val;[,left,right]=disagreements[val];}
    if(key==="left"){left=val;issue="";}
    if(key==="right"){right=val;issue="";}
    if(key==="compare"){
      tab="Compare";left=val;
      issue=Object.keys(disagreements).find(k=>disagreements[k].slice(1,3).includes(val))||"";
      right=issue?disagreements[issue].slice(1,3).find(x=>x!==val):val==="RPE65"?"RPE65-FU":"D03";
    }
    if(key==="experiment"){tab="Virtual lab";experiment=val;}
    if(key==="time")time=val;
    if(key==="scenario")scenario=Number(val);
    if(key==="demonstration")demonstration=val;
    if(key==="variant")variant=val;
    if(key==="filter")filter=val;
    render();
    const target=root.querySelector(`[data-${key}="${CSS.escape(val)}"],[data-select="${key}"]`);
    if(target&&old===tab)target.focus({preventScroll:true});
    if(["part","gene","layer","focus"].includes(key)&&matchMedia("(max-width:970px)").matches){
      const card=root.querySelector(".ob-subject");
      card.focus({preventScroll:true});
      card.scrollIntoView({block:"start"});
    }else if(old!==tab||wasDialog||key==="gene"||key==="focus")root.scrollIntoView({block:"start"});
  }
  const listeners = new AbortController();
  const on=(name, fn)=>root.addEventListener(name,fn,{signal:listeners.signal});
  on("submit",e=>{
    e.preventDefault();
    const input=e.target.querySelector("input"), q=input.value.trim().toLowerCase();
    if(!q)return;
    const g=data.genes.find(g=>g.toLowerCase()===q || aliases[g]?.toLowerCase()===q ||
      aliases[g]?.toLowerCase().split(/ [&/] /).includes(q));
    const region=tissues.concat(organelles).find(x=>[label(x),structures[x].label].some(v=>[q,q+"s"].includes(v.toLowerCase())));
    if(g)handle("gene",g);
    else if(region)handle("part",region);
    else {filter="All";query=q;handle("tab","Studies");}
  });
  on("click",e=>{
    const b=e.target.closest("button");
    if(!b||!Object.keys(b.dataset).length)return;
    const [key,val]=Object.entries(b.dataset)[0];handle(key,val);
  });
  on("change",e=>{if(e.target.dataset.select)handle(e.target.dataset.select,e.target.value);});
  on("input",e=>{
    if(e.target.hasAttribute("data-query")){query=e.target.value;root.querySelector("#ob-results").innerHTML=hits();}
    if(e.target.hasAttribute("data-weight")){
      weight=Number(e.target.value);
      root.querySelector("#weight-now").textContent=weight+"%";
      root.querySelector("#weight-result").innerHTML=weightOutput();
    }
  });
  render();
  return ()=>{observer?.disconnect();listeners.abort();};
}
