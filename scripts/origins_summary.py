from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import json
for f,n in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:
 pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/dejavu/'+n+'.ttf'))
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/Path('reports/Retina-Origins-summary.pdf')
c=Canvas(str(out),pagesize=(595,842),invariant=1)
c.setTitle('Retina Origins | Five questions about retinal degeneration')
c.setAuthor('Retina Origins · computational research summary')
c.setCreator('Retinitis Pigmentosa Research Library')
r=json.loads((ROOT/'manifests/origins/results.json').read_bytes())
ink='#102E3D';teal='#067665';muted='#405B68';rule='#C9DBDE';amber='#994615'
def txt(x,y,text,size=10,font='r',color=ink,align='left'):
 c.setFillColor(HexColor(color)); c.setFont(font,size)
 (c.drawString if align=='left' else c.drawRightString)(x,842-y,text)
def para(y,text,size=10.4,width=503,x=46,color=muted):
 for line in simpleSplit(text,'r',size,width):
  txt(x,y,line,size,'r',color);y+=size*1.48
 return y
def line(y,x=46,x2=549,col=rule,w=.7):
 c.setStrokeColor(HexColor(col)); c.setLineWidth(w);c.line(x,842-y,x2,842-y)
def start(i,title,subtitle):
 txt(46,46,'RETINA ORIGINS',11,'b',teal);txt(549,46,'COMPUTATIONAL RESEARCH   /   DEC 25, 2026',8.2,'b',muted,'right')
 line(60);txt(46,102,title,22,'s');para(126,subtitle,11)
 line(774)
 txt(46,794,'Retinitis Pigmentosa Research Library  •  Daniel M. B. Nepomuceno  •  CC BY-NC-SA 4.0',8,'r',muted)
 txt(46,808,'Campaign 1 summary  /  Research only  /  No clinical use  /  No participants added',8,'r',muted)
 txt(549,804,f'{i} / 2',9,'b',teal,'right')
def link(x,y,id):
 t='PMID '+id
 txt(x,y,t,8.4,'b',teal)
 c.linkURL('https://pubmed.ncbi.nlm.nih.gov/'+id+'/',(x,842-y-3,x+82,842-y+10))
def section(y,t):txt(46,y,t,13,'b')
def num(a):return ('%+.1f'%a).replace('-','−')
start(1,'What changes between tissues?','A mouse model of retinitis pigmentosa showed a stronger light response. Establishing the role of carbon exchange requires observing the interface between tissues.')
section(194,'Photopic response with the Pde6b mutation retained')
para(216,'ERG difference between mice with and without Vhl ablation in rods, in µV. The mean of both eyes counts as one observation per mouse. Nominal 95% intervals were calculated separately for each age.',10)
x=lambda a:202+a*2.05
txt(46,270,'Age',8,'b',muted);txt(120,270,'n per group',8,'b',muted);txt(230,270,'Mean difference and 95% CI (µV)',8,'b',muted)
for v in (-20,0,20,40,60,80,100,120):
 c.setStrokeColor(HexColor(muted if v==0 else rule));c.line(x(v),842-279,x(v),842-381)
 txt(x(v)-7,397,str(v),8,'r',muted)
for i,(age,s) in enumerate(r['F2']['P3']['cone_uV'].items()):
 y=296+i*35
 txt(46,y+3,age+' weeks',10,'b')
 txt(120,y+3,'%s / %s'%tuple(s['n']),9,'r',muted)
 lo,hi=s['welch95']
 line(y,x(lo),x(hi),teal,2);c.setFillColor(HexColor(teal));c.circle(x(s['delta']),842-y,4.5,stroke=0,fill=1)
 txt(549,y+3,num(s['delta'])+' µV',10,'b',teal,'right')
para(422,'Groups included 6 to 8 animals. After correction for three contrasts, only the six-week interval excludes zero. The methods and spreadsheet disagree on the control injection. ERG includes inner retinal circuitry and cannot measure individual cone survival.',10)
line(480);section(508,'Carbon labeling differs by intermediate')
para(530,'Retina and retinal pigment epithelium (RPE) with choroid were studied separately at 21 days. Differences in m+3 labeling at 90 seconds, in pmol/µg of protein.',10)
for j,h in enumerate(['Intermediate','Retina','RPE and choroid']):txt([46,255,371][j],578,h,9.2,'b',teal)
for i,a in enumerate(r['F2']['P4']['contrasts'][1::2]):
 y=602+i*22;line(y-14);txt(46,y,['3-phosphoglycerate','Pyruvate','Lactate'][i],10)
 for xx,k in [(255,'retina'),(371,'epr_coroide')]:txt(xx,y,('%+.3f'%a[k]['delta']).replace('-','−'),10,'b')
para(676,'3-phosphoglycerate and lactate show opposite patterns. The signs are sensitive to the reported variability. None of these quantities directly measures lactate transfer between tissues.',10.3)
txt(46,746,'Sources',9,'b');link(95,746,'39932789');link(191,746,'28901286')
c.showPage()
start(2,'When markers disagree','All five questions remain open. Three observations narrow the range of explanations worth testing.')
section(193,'01   Same peak, no apparent overlap')
para(216,'In rd1 mice, the fractions of cells with elevated cGMP and with TUNEL labeling both peaked on postnatal day 13. Dual labeling showed no apparent colocalization. The first detectable differences from controls appeared at P8 for cGMP and P11 for TUNEL. This population sequence does not determine individual cell fate.')
link(46,299,'23392176');link(142,299,'25392995')
line(318);section(345,'02   High trafficking can coexist with a low signal')
para(368,'Across 34 Scott variants, adding dark signal to trafficking reduced mean error by 0.0072 on the WT-relative scale. The 95% interval was −0.0544 to +0.0574. The gain is inconclusive. The final Chen table remains pending. Active pigment, transducin and recovery need comparison in the same system.')
link(46,446,'30514708');link(142,446,'42525778');link(238,446,'34006992')
line(465);section(492,'03   Disc count cannot determine turnover rate')
para(515,'Rods lacking ROM1 had about twice as many open discs. Both new disc entry and time to closure can alter the count. Measure incorporation and removal in the same animal at a matched time in the light cycle.')
link(46,576,'37991486');link(142,576,'38773095')
line(595);txt(46,622,'WHAT TO MEASURE NEXT',10,'b',teal)
para(647,'Prioritize the intact retina–RPE interface. Measure glucose transport, lactate export, oxygen and local cone function. If the functional difference persists without lactate exchange under verified glucose delivery, obligatory mediation by lactate becomes less likely.',10.5)
para(726,'Exploratory reanalyses of published observations. The synthetic control tested only the study design. No clinical validation was performed.',9.3,503,46,amber)
c.save()
