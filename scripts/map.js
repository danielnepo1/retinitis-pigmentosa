// Use textContent when rendering evidence and external metadata.
const ex=JSON.parse($('phase2').textContent);
data[2].push(...ex.trials);
data[3].push(...ex.pubs);
data.push(...ex.collections);
types.push('Hypotheses','Compounds','Comparisons','Expression','Controls','Map');
labels.push('objective','evidence','field','group','result','node type');
tips.push('B indicates preliminary or indirect human evidence. C indicates convergent preclinical evidence. D indicates exploratory interpretation. No new question has confirmation from controlled clinical studies.',
  'The summaries include adverse and inconclusive findings. They provide no guidance on taking drugs, supplements or combinations.',
  'Each comparison identifies a potentially transferable observation and the main reason for caution.',
  'Medians by donor from two healthy atlases. Organoid contrasts are descriptive. Expression alone does not establish that a gene causes disease.',
  'A indicates a directly relevant controlled comparison, even for negative results. B indicates indirect or preliminary data. C is preclinical. D is exploratory or pending.',
  'Choose a node and follow its connections. Links include counterexamples and do not establish causality or efficacy.');
examples.push('e.g. H01, glia, cones','e.g. metformin, PARP','e.g. Parkinson, RNA','e.g. CLRN1, STAT3','e.g. RPGR, CNTF','e.g. H02, CLRN1, 41992230');
status.expansion='Expanded search';
const titles=new Map(data[3].map(a=>[a[0],a[3]]));
const graph=new Map(data[9].map((x,i)=>[x.id,i]));
const targets=new Map(data[9].map(x=>[x.id,[]]));
for(const e of ex.edges){
  targets.get(e.origin).push([e.target,e.relationship]);
  targets.get(e.target).push([e.origin,e.relationship]);
}
const nameFor=x=>x.type==='Question'?x.name+' · '+data[4].find(v=>v.id===x.name).title:x.name;
const idFor=x=>x.id||x.name||x.context||x.gene||x.nct||x[0];
function choose(i,key){
  selectTab(i);
  const idx=data[i].findIndex(x=>idFor(x)===key);
  if(idx>=0){
    $('q').value=key;
    indices=[idx];page=0;renderCards();
  }
  const parent=$('total');parent.tabIndex=-1;parent.focus();parent.scrollIntoView({block:'start'});
}
function jump(p,i,key,name){
  const b=node('button',p,name||key,'jump');b.onclick=()=>choose(i,key);return b
}
function sources(p,x){
  if(x.hypotheses){
    const j=node('div',p,null,'links');
    for(const id of x.hypotheses.split(' '))jump(j,4,id,'View '+id);
  }
  pmids(p,x.pmid);
  if(x.nct){let refs=node('div',p,null,'links');for(const n of x.nct.split(' '))link(refs,'https://clinicaltrials.gov/study/'+n,n)}
}
function cardExtra(c,r,x){
  if(tab===4){
    tag(r,x.id);tag(r,x.objective);tag(r,'Evidence grade '+x.grade);
    node('h2',c,x.title);node('p',c,x.question);field(c,'Stage',x.stage);
    field(c,'Evidence',x.evidence);field(c,'Limitation',x.limit);
    const d=details(c,'Falsification and novelty');field(d,'Test',x.falsification);field(d,'Novelty',x.novelty);
    field(d,'Connection',x.bridge);field(d,'Genes',x.genes);sources(d,x);
    jump(c,9,'Question|'+x.id,'Explore the map →')
  }
  if(tab===5){
    tag(r,x.evidence);node('h2',c,x.name);field(c,'Context',x.context);node('p',c,x.finding);field(c,'Limitation',x.limit);
    if(x.cid){const refs=node('div',c,null,'links');link(refs,x.pubchem,'PubChem '+x.cid);if(x.chembl)link(refs,x.chembl_record,x.chembl)}
    sources(c,x)
  }
  if(tab===6){
    tag(r,x.area);node('h2',c,x.context);node('p',c,x.observation);field(c,'Limitation',x.caution);field(c,'Context genes',x.genes);sources(c,x)
  }
  if(tab===7){
    tag(r,x.group);tag(r,x.hgnc);node('h2',c,x.gene);
    field(c,'Ensembl',x.ensembl);field(c,'Other symbols searched',x.aliases);
    const d=details(c,'Healthy retina · median by donor');
    node('p',d,'CPM means counts per million. Bars use a logarithmic scale relative to the maximum for this gene. Fractions show donors with a detectable signal among eligible donors.','muted');
    if(!x.expr.length)node('p',d,'No estimate available in the atlases.');
    let high=Math.max(.001,...x.expr.map(a=>Math.log1p(+a[2])));
    for(const [geo,cell,n,s,t] of x.expr){
      const row=node('div',d,null,'barrow');
      node('span',row,geo.slice(3)+' · '+cell);
      const bar=node('span',row,null,'track');let fill=node('span',bar);fill.style.width=(100*Math.log1p(+n)/high)+'%';
      node('span',row,fmt(+n)+' CPM · '+s+'/'+t);
    }
    for(const [geo,pm] of [['137537','31653841'],['148077','32555229']])link(node('div',d),pmid(pm),'GSE'+geo);
    const t=details(c,'Organoid and epithelial contrasts');
    node('p',t,'Log₂ ratio of medians after adding 1 CPM. A dagger (†) marks an unstable signal after removing one replicate or expression below 1 CPM. CEP290 compares halofantrine with vehicle.','muted');
    for(const [org,label,num,ok,stable] of x.models)field(t,org+' · '+label,fmt(+num)+(ok==='1'&&stable==='1'?'':' †'));
    if(!x.models.length)node('p',t,'No estimate in this series.');
    if(x.rdh.gene)field(t,'RDH12 on the VST scale, difference in medians', 'Dominant '+fmt(+x.rdh.delta_ad)+' · recessive '+fmt(+x.rdh.delta_ar)+'. Do not compare magnitude with CPM ratios.');
    const refs=node('div',c,null,'links');link(refs,x.url,'HGNC');
    if(graph.has('Gene|'+x.gene))jump(refs,9,'Gene|'+x.gene,'View on map');
  }
  if(tab===8){
    tag(r,x.result);tag(r,'Evidence grade '+x.grade);node('h2',c,x.name);field(c,'Outcome',x.outcome);node('p',c,x.interpretation);sources(c,x);
    if(x.name.includes('LUMEOS'))link(c,'https://onderzoekmetmensen.nl/en/node/52296/pdf','Official summary')
  }
}
function mapCard(){
  $('previous').parentElement.hidden=true;
  $('previous').parentElement.style.display='none';
  if(!indices.length)return;
  const m=node('article',$('list'),null,'mapCard');
  const sel=node('select',m);sel.setAttribute('aria-label','Network node');
  for(const j of indices){const x=data[9][j];sel.add(new Option(x.type+' · '+nameFor(x),j))}
  const box=node('div',m);
  function focus(){
    box.replaceChildren();
    const x=data[9][+sel.value];
    const adj=targets.get(x.id);
    const info=node('div',box,null,'focus');
    const heading=node('h2',info,nameFor(x));heading.tabIndex=-1;
    $('total').textContent=fmt(indices.length)+' options · '+fmt(adj.length)+' connections from this node';
    let pos={'Question':4,'Compound':5,'Context':6,'Gene':7,'Control':8,'PMID':3,'NCT':2}[x.type];
    if(pos!==undefined){
      const f=data[pos].find(item=>idFor(item)===x.name);
      if(f){
        node('p',info,f.question||f.finding||f.observation||f.interpretation||f.title||titles.get(x.name)||f.group);
        if(f.limit||f.caution)node('p',info,f.limit||f.caution,'alert');
        jump(info,pos,x.name,'Open in '+types[pos]+' →')
      }
    }
    const cols=node('div',box,null,'cols');
    const groups=new Map();
    for(const [k,rel] of adj){
      const dest=data[9][graph.get(k)];
      if(!groups.has(dest.type))groups.set(dest.type,[]);
      groups.get(dest.type).push([dest,rel])
    }
    for(const type of ['Question','Gene','Context','Compound','PMID','NCT','Objective','Mechanism','Control']){
      if(!groups.has(type))continue;
      const items=groups.get(type);
      const block=node('section',cols);
      node('h3',block,type+' · '+items.length);
      const row=node('div',block,null,'tags');
      for(const [dest,rel] of items){
        const b=node('button',row,nameFor(dest),'jump');
        b.title=titles.get(dest.name)||rel;b.onclick=()=>choose(9,dest.id)
      }
    }
    const links=node('div',box,null,'links');
    const reset=node('button',links,'View all nodes');reset.onclick=()=>{selectTab(9);$('q').focus()};
  }
  sel.onchange=focus;focus()
}
