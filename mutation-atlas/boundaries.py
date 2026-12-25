"""Neighboring base conference on the genome when the encoding sequence is interrupted."""
from atlas import transcripts, COMP
from sources import C, D, write
import bisect, hashlib, struct, urllib.request

URL='https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.2bit'

def positions(file):
    # TwoBit format of UCSC, hg38 edition of 30/04/2015.
    def u32():return struct.unpack('<I',file.read(4))[0]
    assert u32()==0x1a412743 and u32()==0
    count=u32()
    assert u32()==0
    offsets={}
    for _ in range(count):
        label=file.read(file.read(1)[0]).decode()
        offsets[label]=u32()
    for g,m in sorted(transcripts().items()):
        if not m['aa']:continue
        file.seek(offsets['chr'+m['chrom']])
        size=u32()
        n=u32()
        starts=[u32() for _ in range(n)]
        ends=[p+u32() for p in starts]
        file.seek(8*u32()+4,1)
        start=file.tell()
        def base(pos):
            k=pos-1
            assert 0<=k<size
            j=bisect.bisect_right(starts,k)-1
            assert j<0 or ends[j]<=k
            file.seek(start+k//4)
            return 'TCAG'[(file.read(1)[0]>>(6-2*(k%4)))&3]
        for j,(pos,exon,_) in enumerate(m['sites']):
            ref=base(pos)
            reverse=m['strand']=='-'
            assert (ref.translate(COMP) if reverse else ref)==m['seq'][j], (g,pos)
            if 0<j<len(m['seq'])-1 and m['sites'][j-1][1]==exon==m['sites'][j+1][1]:continue
            triplet=base(pos-1)+ref+base(pos+1)
            if reverse:triplet=triplet[::-1].translate(COMP)
            yield dict(gene=g,cds=j+1,position=pos,context_genomic=triplet,cpg=int('CG' in triplet))

if __name__=='__main__':
    target=C/'hg38.2bit'
    if not target.exists():urllib.request.urlretrieve(URL,target)
    with target.open('rb') as file:
        assert hashlib.file_digest(file,'md5').hexdigest()=='dcc3ea27079aa6dc3f9deccd7275e0f8'
    with target.open('rb') as file:
        write(D/'boundaries.csv',positions(file))
