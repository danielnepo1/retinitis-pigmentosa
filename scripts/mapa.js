// A seleção do mapa navega pelo grafo tipado. O texto externo sempre usa textContent.
const ex=JSON.parse($('fase2').textContent);
data[2].push(...ex.trials);
data[3].push(...ex.pubs);
data.push(...ex.collections);
tipos.push('Hipóteses','Substâncias','Comparações','Expressão','Controles','Mapa');
labels.push('objetivo','evidência','área','grupo','resultado','tipo de nó');
dicas.push('B indica suporte humano indireto ou inicial. C indica convergência pré-clínica. D indica interpretação exploratória. Nenhuma pergunta nova tem confirmação clínica controlada.',
  'As fichas incluem danos e achados inconclusivos. Não orientam uso de medicamentos, suplementos ou combinações.',
  'Cada ponte identifica uma observação transferível e a principal razão para ter cautela.',
  'Medianas por doador em dois atlas saudáveis. As diferenças entre organoides são descritivas. A expressão de um gene não prova que ele cause a doença.',
  'A indica comparação controlada diretamente pertinente, inclusive quando o resultado é negativo. B indica dados indiretos ou iniciais, C é pré-clínico e D é exploratório ou pendente.',
  'Escolha um ponto da rede e siga os botões para ver conexões. As ligações incluem contraexemplos. Não implicam causalidade nem eficácia.');
exemplos.push('Ex. H01, glia, cones','Ex. metformina, PARP','Ex. Parkinson, RNA','Ex. CLRN1, STAT3','Ex. RPGR, CNTF','Ex. H02, CLRN1, 41992230');
status.expansao='Expansão temática';
const titles=new Map(data[3].map(a=>[a[0],a[3]]));
const graph=new Map(data[9].map((x,i)=>[x.id,i]));
const targets=new Map(data[9].map(x=>[x.id,[]]));
for(const e of ex.edges){
  targets.get(e.origem).push([e.destino,e.relacao]);
  targets.get(e.destino).push([e.origem,e.relacao]);
}
const nameFor=x=>x.tipo==='Pergunta'?x.nome+' · '+data[4].find(v=>v.id===x.nome).titulo:x.nome;
const idFor=x=>x.id||x.nome||x.contexto||x.gene||x.nct||x[0];
function choose(i,key){
  selecionar(i);
  const idx=data[i].findIndex(x=>idFor(x)===key);
  if(idx>=0){
    $('q').value=key;
    indices=[idx];pag=0;desenhar();
  }
  const parent=$('total');parent.tabIndex=-1;parent.focus();parent.scrollIntoView({block:'start'});
}
function jump(p,i,key,name){
  const b=node('button',p,name||key,'jump');b.onclick=()=>choose(i,key);return b
}
function sources(p,x){
  if(x.hipoteses){
    const j=node('div',p,null,'links');
    for(const id of x.hipoteses.split(' '))jump(j,4,id,'Ver '+id);
  }
  pmids(p,x.pmid);
  if(x.nct){let refs=node('div',p,null,'links');for(const n of x.nct.split(' '))link(refs,'https://clinicaltrials.gov/study/'+n,n)}
}
function cardExtra(c,r,x){
  if(aba===4){
    tag(r,x.id);tag(r,x.objetivo);tag(r,'Suporte '+x.grau);
    node('h2',c,x.titulo);node('p',c,x.pergunta);campo(c,'Estágio',x.etapa);
    campo(c,'Evidência',x.evidencia);campo(c,'Limite',x.limite);
    const d=details(c,'Como refutar e o que é novo');campo(d,'Teste',x.refutacao);campo(d,'Originalidade',x.novidade);
    campo(d,'Relação',x.ponte);campo(d,'Genes',x.genes);sources(d,x);
    jump(c,9,'Pergunta|'+x.id,'Explorar no mapa →')
  }
  if(aba===5){
    tag(r,x.evidencia);node('h2',c,x.nome);campo(c,'Contexto',x.contexto);node('p',c,x.achado);campo(c,'Limite',x.limite);
    if(x.cid){const refs=node('div',c,null,'links');link(refs,x.pubchem,'PubChem '+x.cid);if(x.chembl)link(refs,x.registro_chembl,x.chembl)}
    sources(c,x)
  }
  if(aba===6){
    tag(r,x.area);node('h2',c,x.contexto);node('p',c,x.observacao);campo(c,'Limite',x.cautela);campo(c,'Genes de contexto',x.genes);sources(c,x)
  }
  if(aba===7){
    tag(r,x.grupo);tag(r,x.hgnc);node('h2',c,x.gene);
    campo(c,'Ensembl',x.ensembl);campo(c,'Outros símbolos pesquisados',x.aliases);
    const d=details(c,'Retina saudável · mediana por doador');
    node('p',d,'CPM é a contagem por milhão. A barra usa escala logarítmica relativa ao máximo deste gene. A fração indica doadores com sinal entre os qualificados.','muted');
    if(!x.expr.length)node('p',d,'Sem estimativa disponível nos atlas.');
    let high=Math.max(.001,...x.expr.map(a=>Math.log1p(+a[2])));
    for(const [geo,cell,n,s,t] of x.expr){
      const row=node('div',d,null,'barrow');
      node('span',row,geo.slice(3)+' · '+cell);
      const bar=node('span',row,null,'track');let fill=node('span',bar);fill.style.width=(100*Math.log1p(+n)/high)+'%';
      node('span',row,fmt(+n)+' CPM · '+s+'/'+t);
    }
    for(const [geo,pm] of [['137537','31653841'],['148077','32555229']])link(node('div',d),pmid(pm),'GSE'+geo);
    const t=details(c,'Organoides e epitélio · contrastes');
    node('p',t,'Log₂ da razão das medianas após somar 1 CPM. O símbolo † indica sinal instável ao retirar uma réplica ou expressão abaixo de 1 CPM. CEP290 compara halofantrina com veículo.','muted');
    for(const [org,label,num,ok,stable] of x.modelos)campo(t,org+' · '+label,fmt(+num)+(ok==='1'&&stable==='1'?'':' †'));
    if(!x.modelos.length)node('p',t,'Sem estimativa nesta série.');
    if(x.rdh.gene)campo(t,'RDH12 em escala VST, diferença de medianas', 'Dominante '+fmt(+x.rdh.delta_ad)+' · recessiva '+fmt(+x.rdh.delta_ar)+'. Não comparar a magnitude com as razões em CPM.');
    const refs=node('div',c,null,'links');link(refs,x.url,'HGNC');
    if(graph.has('Gene|'+x.gene))jump(refs,9,'Gene|'+x.gene,'Ver no mapa');
  }
  if(aba===8){
    tag(r,x.resultado);tag(r,'Suporte '+x.grau);node('h2',c,x.nome);campo(c,'Desfecho',x.desfecho);node('p',c,x.leitura);sources(c,x);
    if(x.nome.includes('LUMEOS'))link(c,'https://onderzoekmetmensen.nl/en/node/52296/pdf','Resumo oficial')
  }
}
function mapCard(){
  $('ant').parentElement.hidden=true;
  $('ant').parentElement.style.display='none';
  if(!indices.length)return;
  const m=node('article',$('lista'),null,'mapCard');
  const sel=node('select',m);sel.setAttribute('aria-label','Ponto da rede');
  for(const j of indices){const x=data[9][j];sel.add(new Option(x.tipo+' · '+nameFor(x),j))}
  const box=node('div',m);
  function focus(){
    box.replaceChildren();
    const x=data[9][+sel.value];
    const adj=targets.get(x.id);
    const info=node('div',box,null,'focus');
    const heading=node('h2',info,nameFor(x));heading.tabIndex=-1;
    $('total').textContent=fmt(indices.length)+' opções · '+fmt(adj.length)+' ligações deste ponto';
    let pos={'Pergunta':4,'Substância':5,'Contexto':6,'Gene':7,'Controle':8,'PMID':3,'NCT':2}[x.tipo];
    if(pos!==undefined){
      const f=data[pos].find(item=>idFor(item)===x.nome);
      if(f){
        node('p',info,f.pergunta||f.achado||f.observacao||f.leitura||f.titulo||titles.get(x.nome)||f.grupo);
        if(f.limite||f.cautela)node('p',info,f.limite||f.cautela,'alert');
        jump(info,pos,x.nome,'Abrir em '+tipos[pos]+' →')
      }
    }
    const cols=node('div',box,null,'cols');
    const groups=new Map();
    for(const [k,rel] of adj){
      const dest=data[9][graph.get(k)];
      if(!groups.has(dest.tipo))groups.set(dest.tipo,[]);
      groups.get(dest.tipo).push([dest,rel])
    }
    for(const type of ['Pergunta','Gene','Contexto','Substância','PMID','NCT','Objetivo','Mecanismo','Controle']){
      if(!groups.has(type))continue;
      const items=groups.get(type);
      const block=node('section',cols);
      node('h3',block,type+' · '+items.length);
      const row=node('div',block,null,'tags');
      for(const [dest,rel] of items){
        const b=node('button',row,nameFor(dest),'jump');
        b.title=titles.get(dest.nome)||rel;b.onclick=()=>choose(9,dest.id)
      }
    }
    const links=node('div',box,null,'links');
    const reset=node('button',links,'Ver todos os pontos');reset.onclick=()=>{selecionar(9);$('q').focus()};
  }
  sel.onchange=focus;focus()
}
