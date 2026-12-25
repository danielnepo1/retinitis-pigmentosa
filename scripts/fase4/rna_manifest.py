"""Enrich public RNA sample manifests without guessing biological independence."""
import csv,io,json,re
from pathlib import Path
import rna

def parse_soft(text):
    out=[]
    for block in text.split('^SAMPLE = ')[1:]:
        gsm=block.splitlines()[0];fields={};ch={};desc=[]
        for line in block.splitlines()[1:]:
            if ' = ' not in line:continue
            key,value=line.split(' = ',1)
            if key=='!Sample_characteristics_ch1' and ': ' in value:
                k,v=value.split(': ',1);ch[k]=v
            elif key=='!Sample_description':desc.append(value)
            else:fields[key]=value
        out.append(dict(gsm=gsm,title=fields.get('!Sample_title',''),description=' | '.join(desc),characteristics=ch,
                        source=fields.get('!Sample_source_name_ch1','')))
    return out

def norm(x):return re.sub('[^a-z0-9]','',x.lower().replace('.bam','').replace('library name:',''))

def main():
    previous=rna.rows(rna.MAN/'rna_fontes.csv');sample_rows=[];all_meta={}
    for g in ['GSE148300','GSE206529','GSE327431','GSE271751','GSE283720']:
        u=f'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={g}&targ=gsm&form=text&view=full'
        p=rna.obtain(g+'_samples.metadata',u,limit=2000000,license='metadados GEO publicos')
        data=parse_soft(p.read_text());all_meta[g]=data
        for r in data:
            ch=r['characteristics'];descr=r['description'];title=r['title']
            label=next((s.split('Library name: ')[-1] for s in descr.split(' | ') if s.startswith('Library name: ')),descr.split(' | ')[0])
            line=ch.get('cell line','nao_informada')
            if g=='GSE206529' and line=='iPSCs':
                match=re.search(r'\d+c\d+',descr);line=match.group(0) if match else 'iPSCs_sem_codigo'
            if g in ['GSE283720','GSE271751']:
                parts=label.split('_');line='_'.join(parts[:2]) if len(parts)>1 else 'nao_informada'
            sample_rows.append(dict(accession=g,amostra=r['gsm'],titulo=title,coluna_origem=label,linhagem=line,
                doador=ch.get('donor','nao_informado; nao inferir do BioSample'),organoides='nao_informado',
                diferenciacao=ch.get('differentiation','nao_informada'),pool='nao_informado',
                tempo=ch.get('time',ch.get('developmental stage','nao_informado')),
                condicao=ch.get('genotype',ch.get('group',title)),lote=ch.get('batch','nao_informado'),
                tipo_celular=ch.get('tissue/cell type',ch.get('tissue',r['source'])),
                tratamento=ch.get('treatment','nao_informado'),unidade='biblioteca/cultura; independencia biologica nao demonstrada',
                caracteristicas=json.dumps(ch,ensure_ascii=False),url='https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc='+r['gsm']))
    rna.save(rna.MAN/'rna_amostras_geo.csv',sample_rows)
    # Link matrix columns by explicit title or description. Report abstention for unmatched names.
    joins=[]
    for fn in ['rna_unidades_bulk.csv','rna_unidades_rdh12.csv']:
        updated=[]
        for row in rna.rows(rna.MAN/fn):
            g=row['accession'].split('|')[-1];label=row['amostra'];matched=[]
            for rr in sample_rows:
                if rr['accession']!=g:continue
                names=[rr['titulo'],rr['coluna_origem']]
                if g=='GSE327431':
                    donor=rr['doador'].split()[0]
                    names+=[re.sub('^[^.]+',donor,n) for n in names]
                if norm(label) in {norm(n) for n in names}:matched.append(rr)
            row['geo_sample']=matched[0]['amostra'] if len(matched)==1 else 'nao_resolvido'
            if len(matched)==1:
                m=matched[0]
                for k in ['linhagem','doador','tempo','condicao','lote']:row[k]=m[k]
                row['origem']='metadados GEO; ' + m['url']
            else:row['linhagem']='nao_resolvida_por_metadados'
            joins.append(dict(serie=g,coluna=label,amostra_geo=row['geo_sample'],correspondencias=len(matched)))
            updated.append(row)
        rna.save(rna.MAN/fn,updated)
    rna.save(rna.OUT/'ligacao_metadados.csv',joins)
    # ENA runs are libraries, not eight independent donors.
    ena=list(csv.DictReader(io.StringIO((rna.CACHE/'rpgr_ena.metadata').read_text()),delimiter='\t'))
    rna.save(rna.MAN/'rna_unidades_rpgr.csv',[dict(accession='SRP535874',amostra=r['run_accession'],biosample=r['sample_accession'],linhagem='RPGR_paciente' if 'RPGR-associated' in r['experiment_title'] else 'controle_DYR0100',doador=r['sample_accession']+'_codigo_biologico_nao_replica',organoides='2-3; numero por biblioteca nao explicitado',diferenciacao='nao_resolvida',pool='biblioteca_'+r['run_accession'],tempo=re.search(r'days (\d+)',r['experiment_title']).group(1),condicao='RPGR' if 'RPGR-associated' in r['experiment_title'] else 'controle',lote='nao_resolvido',tipo_celular='organoide; anotacoes no RDS nao baixado',bytes_fastq=sum(int(x) for x in r['fastq_bytes'].split(';')),unidade='1 biblioteca por condicao/tempo; 2 BioSamples no estudo') for r in ena])
    # Explicit licensing provenance for processed RPGR dataset, distinct from article rights.
    d=json.loads((rna.CACHE/'datacite_v5.metadata').read_text())['data']['attributes']
    rna.source('RPGR_dataset_licenca','Li et al.','10.6084/m9.figshare.26240633.v5','publico; RDS nao baixado',d['rightsList'][0]['rights'],'cache:datacite_v5.metadata',rna.digest(rna.CACHE/'datacite_v5.metadata'),'consulta de rightsList','API Figshare campos nulos; DataCite CC BY 4.0','https://api.datacite.org/dois/10.6084/m9.figshare.26240633.v5')
    papers=[
        ('41595581','Bellapianta et al.','10.3390/biomedicines14010045','CC BY 4.0'),
        ('39592612','Li et al.','10.1038/s41597-024-04124-z','CC BY-NC-ND 4.0'),
        ('32531192','Lane et al.','10.1016/j.stemcr.2020.05.007','CC BY 4.0'),
        ('35974011','Rodrigues et al.','10.1038/s41536-022-00235-6','CC BY 4.0'),
        ('40365019','Mejecase et al.','10.3389/fcell.2025.1511066','CC BY 4.0'),
        ('42884126','Mejecase et al.','10.3390/ijms27198880','CC BY 4.0'),
        ('42183349','Kim et al.','10.21203/rs.3.rs-9511432/v1','CC BY 4.0'),
        ('31653841','Menon et al.','10.1038/s41467-019-12780-8','CC BY 4.0'),
        ('32555229','Yan et al.','10.1038/s41598-020-66092-9','CC BY 4.0')]
    paperfile=rna.MAN/'rna_artigos.csv'
    rna.save(paperfile,[dict(pmid=pmid,autor=author,doi=doi,licenca_artigo=license,url='https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/',verificacao='PubMed get_copyright_status; auditoria 2026-12-24; artigo distinto de dados') for pmid,author,doi,license in papers])
    for pmid,author,doi,license in papers:
        rna.source('PMID'+pmid,author,doi,'publico; metadados auditados',license,str(paperfile.relative_to(rna.ROOT)),rna.digest(paperfile),'curadoria de metadados PubMed; nao texto integral','direitos do artigo; nao substituir licenca do deposito','https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/')
    rna.save(rna.MAN/'rna_fontes.csv',{r['id']:r for r in previous+rna.SOURCES}.values(),['id','autor','versao','acesso','licenca','arquivo','sha256','transformacao','achado','url'])
    print('GEO samples',len(sample_rows),'matched columns',sum(r['correspondencias']==1 for r in joins),'/',len(joins))

if __name__=='__main__':main()
