'Three-page summary with estimates and caveats from the audited extension tables.'
import os
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'results/phase5_ext'
DEST = ROOT/'reports/Phase5-continuation.pdf'
W,H = A4
M = 39
B = W-2*M
INK = '#142F43'
TEAL = '#046D67'
RED = '#A14124'
LIGHT = '#ECF5F3'
GRAY = '#425B67'

for name, suffix in [('D',''), ('B','-Bold')]:
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/dejavu/DejaVuSans'+suffix+'.ttf'))
os.environ['SOURCE_DATE_EPOCH'] = str(int(datetime(2026,12,24,tzinfo=timezone.utc).timestamp()))
c = canvas.Canvas(str(DEST),pagesize=A4, invariant=1, pageCompression=1)
c.setCreator('Retinitis Pigmentosa Research Library')
c.setSubject('Executive summary of research on RHO, metabolism, RNA and functional recovery')
c.setAuthor('Retinitis Pigmentosa Research Library')
c.setTitle('Phase 5 | What changed with new functional measurements?')


def bar(x,y,w,h,color):
    c.setFillColor(colors.HexColor(color))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)


def line(y, string, size=10, font='D', color=INK, x=M, right=False, limit=B):
    assert pdfmetrics.stringWidth(string,font,size) <= limit+0.1, string
    c.setFont(font,size)
    c.setFillColor(colors.HexColor(color))
    (c.drawRightString if right else c.drawString)(x,H-y,string)


def para(y, string, size=10.5, color=INK, w=B, x=M, stop=779, font='D'):
    lines = simpleSplit(string,font,size,w)
    end = y + size*1.41*(len(lines)-1)
    assert end <= stop, (string[:35],end,stop)
    for i,s in enumerate(lines):
        line(y + size*1.41*i,s,size,font,color,x,limit=w)
    return end


def page(n,topic,title):
    bar(0,0,W,6,TEAL)
    line(36,'RETINITIS PIGMENTOSA    /    PHASE 5 EXTENSION',8.5,'B',TEAL)
    line(36,'DEC 24, 2026     ·     %02d / 03'%n,8.5,'B',GRAY,W-M,True)
    line(67,topic,10,'B',RED)
    line(97,title,21.0,'B')
    bar(M,789,B,1,'#C7D7D6')
    line(809,'Translational research   /   Public data and aggregate results',8.3,'D',GRAY)
    line(809,'December 24, 2026 edition',8.3,'B',TEAL,W-M,True)


def plot(y,path,h):
    path = OUT/path
    with Image.open(path) as im:
        w0,h0 = im.size
    scale = min(B/w0,h/h0)
    c.drawImage(ImageReader(str(path)), (W-w0*scale)/2, H-y-h0*scale, w0*scale,h0*scale,mask='auto')


def panel(y,h,title,text):
    bar(M,y,B,h,LIGHT)
    bar(M,y,3,h,TEAL)
    line(y+21,title,11.8,'B',TEAL,M+14)
    para(y+40,text,10.1,w=B-28,x=M+14,stop=y+h-9)


page(1,'01    /    RHODOPSIN','Trafficking and light response can differ')
para(125,'Of 34 RHO substitutions, 23 reached the 0.70 trafficking cutoff. In 9 of these 23, the normalized light signal fell below the same cutoff. Five discrepancies persisted after accounting for reported error margins.',11.3,stop=166)
plot(177,'rho/function.png',244)
para(437,'Trafficking in human HEK293T cells and human rhodopsin signaling in yeast. The cutoff describes the assays. Selection precludes estimates of clinical prevalence.',9.1,GRAY,stop=457)
line(487,'An association in the targeted panel did not guarantee transfer',12,'B')
para(509,'Holding out entire positions, trafficking alone reduced mean absolute error from 0.488 to 0.307. Adding trafficking to chemistry and position reduced error by 0.071, with a 95% interval of −0.037 to +0.174. The incremental gain remains uncertain.',stop=554)
para(574,'At 20 distinct positions in another panel from the same lab, error was 0.449 for the extended model and 0.269 for the simple mean. Only one of 20 substitutions had trafficking below 0.70. Selection, scale and host may limit transfer.',stop=621)
panel(641,96,'The most informative test','Obtain Chen Dataset S02 with its data dictionary and test predictions of light-induced activity at held-out positions. Separate dark activity, abundance and ligand response. A164V showed a low signal in yeast and functional pigment in a mammalian system.')
para(758,'Sources    Scott, Genetics, PMID 30514708 and Toronto thesis, 1807/102948. Manian, PMID 42525778. Chen, DOI 10.1073/pnas.2624087123. See RHO.md for analysis and intervals.',8.5,GRAY)
c.showPage()

page(2,'02    /    ENERGY, RNA AND LYSOSOMES','Tissue averages can hide cell differences')
line(123,'Metabolism   /   Six measurements from the same retina',12.0,'B',TEAL)
plot(136,'energy/transfer.png',196)
para(349,'At P4, with six samples per group, predicting ATP proportional to NAD+ yielded a gain of +0.132 over persistence, with an interval of −0.301 to +0.450. Published normalization changed this to −0.044. In another study, with 1,9-DDF, ATP and cone labeling reached 114% and 9% of control. These are means from different assays. Arr3 does not measure vision.',10,stop=399)
line(429,'Glia   /   The late CLRN1 decline did not recur',12,'B',TEAL)
plot(441,'rna/glia.png',192)
para(649,'Across 21 USH2A and USH1C organoids, the four primary CLRN1 contrasts were positive. One changed sign in an influence analysis with an alternative label. Controls overlap and lines are few. With ASCL1, neuronal signal magnitude depended on sequencing depth.',10,stop=688)
para(711,'IDUA   /   In healthy RPE, only two of four donors had detectable RNA in both regions. Filtering nuclei reversed the regional contrast. The tissue where injury begins remains unknown.',10,INK,stop=746)
para(760,'Sources    PMID 34878972 and 38739438. GEO GSE220155, GSE290344, GSE337805, GSE246169 and GSE322628. See ENERGY.md, RNA.md and LYSOSOMES.md for units, sensitivity and limits.',8.5,GRAY)
c.showPage()

page(3,'03    /    VISUAL FUNCTION AND DECISIONS','What the clinical data support')
line(132,'PIONEER   /   Sensitivity and task performance',12.4,'B',TEAL)
for i,(n,k) in enumerate([('6 of 10','sensitivity threshold'),('4 of 8','improved task scores'),('0 to 4','both documented')]):
    x=M+i*B/3
    bar(x,150,B/3-4,65,LIGHT)
    line(180,n,19,'B',RED if i==2 else INK,x+10)
    line(199,k,9,'D',GRAY,x+10,limit=B/3-16)
para(236,'This open-label study focused on safety. One transient ocular arterial occlusion was severe. The 0.6 log threshold was retrospective. The sponsor provided data on tasks using goggles. Even varying the outcomes for the two missing participants, the totals allow either positive or negative associations. The 2021 case belongs to the same series.',10.4,stop=304)
line(326,'Transplantation and glia   /   Identifying recovery',12.4,'B',TEAL)
para(347,'In five Hirami documents, graft survival was anatomical. The last amendment corrected the direction of the light threshold. Persistence for 104 weeks in two people does not establish local integration. In PROX1 models, stage and duration matter. Preservation, neurogenesis and circuit transmission still need to be distinguished.',10.4,stop=409)
line(438,'Access and validation priorities',13,'B')
for i,(day,s) in enumerate([
 ('30 days','Verify access to S02 and its dictionary through authorized channels. Once contact is authorized, confirm eligibility for RUSH2A with the custodian.'),
 ('90 days','Apply the frozen protocol if S02 is available. Otherwise keep the test blocked and seek another activity series with verifiable reference and denominators.'),
 ('180 days','Compare cone energy and function in the same unit if available. Require independent differentiations for RNA and task results by visit.')]):
    y=466+i*55
    line(y,day,10.4,'B',TEAL)
    para(y,s,10,w=B-79,x=M+79,stop=y+33)
panel(629,98,'No purchase is justified at present','Access to the Chen article alone may exclude the XLSX. The PIONEER appendix could resolve agreement only with a joint table. No result establishes a cure, combination efficacy or full visual recovery.')
para(751,'Sources    PIONEER, PMID 42842903, NCT03326336 and sponsor release. Hirami, PMID 38065067 and DOI 10.17632/963bbxfx9s.1. See CLINICAL.md, ASSESSMENT.md and PENDING_ACCESS.md.',8.5,GRAY)
c.showPage()
c.save()
print('Summary · 3 pages')
