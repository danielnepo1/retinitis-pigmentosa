"""Public consultation gnomAD, aggregated results and version GRCh38, without individual cases."""
import json, time, urllib.request
from sources import C, genes

QUERY='{gene(gene_symbol:"%s",reference_genome:GRCh38){gene_id symbol variants(dataset:gnomad_r4){variant_id exome{ac an filters} genome{ac an filters}}}}'
GN=C/'gn'

def fetch(g):
    file=GN/(g+'.json')
    if file.exists():return
    req=urllib.request.Request('https://gnomad.broadinstitute.org/api',
        data=json.dumps(dict(query=QUERY%g)).encode(),headers={'Content-Type':'application/json'})
    try:
        raw=urllib.request.urlopen(req,timeout=55).read()
        data=json.loads(raw)
        if data.get('errors'):print('Error',g,str(data['errors'])[:150],flush=True)
        elif data['data']['gene']:
            file.write_bytes(raw)
            print(g,len(data['data']['gene']['variants']),flush=True)
        else:print(g,'missing',flush=True)
    except Exception as e:
        print(g,str(e)[:120],flush=True)
        if getattr(e,'code',0)==429:time.sleep(65)
    time.sleep(6.2)

if __name__=='__main__':
    GN.mkdir(exist_ok=True)
    priority='RHO USH2A RPGR PDE6B PRPF31 EYS CRB1 RPE65 ABCA4 PRPH2 RP1 PDE6A MERTK RDH12 CNGB1 RP2 TULP1 CLRN1'.split()
    for g in priority+sorted(set(genes())-set(priority)):
        fetch(g)
