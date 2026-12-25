'Three-page summary with figures from the analyses.'
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2]
W, H = A4
PAD = 43
AREA = W - 2 * PAD
NAVY, GREEN, GREY, AMBER = '#112E42', '#096459', '#425C68', '#904317'
FONTS = Path('/usr/share/fonts/truetype/dejavu')
for code, file in [('D', 'DejaVuSans'), ('B', 'DejaVuSans-Bold')]:
    pdfmetrics.registerFont(TTFont(code, str(FONTS / (file + '.ttf'))))


def write(x, y, s, size=10, color=NAVY, font='D'):
    if x + pdfmetrics.stringWidth(s, font, size) > W - PAD + .01:
        raise ValueError(s)
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font, size)
    pdf.drawString(x, H - y, s)


def paragraph(y, s, size=10.4, lead=15, color=NAVY, pad=0):
    for line in simpleSplit(s, 'D', size, AREA - 2 * pad):
        write(PAD + pad, y, line, size, color)
        y += lead
    return y


def page(i, category, title, intro):
    pdf.setFillColor(HexColor(GREEN))
    pdf.rect(PAD, H - 32, 38, 4, fill=1, stroke=0)
    write(PAD, 53, 'RETINITIS PIGMENTOSA    /    PHASE 5    •    ' + category, 9.4, GREEN, 'B')
    write(PAD, 92, title, 22, NAVY, 'B')
    y = paragraph(118, intro, 11.2, 16, GREY)
    pdf.setStrokeColor(HexColor('#C2D7D8'))
    pdf.line(PAD, 48, W - PAD, 48)
    write(PAD, H - 29, 'Computational research    /    Dec 24, 2026    /    Report and sources on GitHub', 8.5, GREY)
    pdf.linkURL('https://github.com/danielnepo1/retinose-pigmentar',
                (PAD, 22, 416, 42), relative=0, thickness=0)
    write(W - 84, H - 29, '0%d / 03' % i, 9, GREEN, 'B')
    return y + 8


def chart(y, path, note):
    im = ImageReader(str(ROOT / 'results/phase5' / path))
    w, h = im.getSize()
    height = AREA * h / w
    pdf.drawImage(im, PAD, H - y - height, AREA, height)
    return paragraph(y + height + 11, note, 8.2, 11.4, GREY) + 13


def block(y, title, msg):
    write(PAD, y, title, 12.3, GREEN, 'B')
    return paragraph(y + 19, msg) + 13


def end(y, msg):
    y = max(y, 712)
    pdf.setFillColor(HexColor('#EAF4F1'))
    pdf.roundRect(PAD, H - y - 68, AREA, 68, 6, fill=1, stroke=0)
    write(PAD + 12, y + 17, 'RESEARCH DECISION', 8.6, AMBER, 'B')
    if paragraph(y + 33, msg, 9.1, 12.4, NAVY, 12) > y + 71 or y + 68 > H - 56:
        raise ValueError('Content exceeds the available page space')
    pdf.showPage()


if __name__ == '__main__':
    pdf = Canvas(str(ROOT / 'reports/Phase5-summary.pdf'), pagesize=A4, invariant=1)
    pdf.setTitle('Retinitis pigmentosa • Phase 5 research decisions')
    pdf.setAuthor('Retinitis Pigmentosa Research Library')
    pdf.setCreator('Retinitis Pigmentosa Research Library')
    y = page(1, 'RHODOPSIN', 'The predictive gain did not hold up',
             'Does the molecular response to YC-001 add to baseline expression when predicting surface response to another compound? In the external panel, mean absolute error rose from 0.3998 to 0.4213.')
    y = chart(y, 'rho/transfer.png',
              'Manian, McKee and Roushar. The outcome is the log₂ ratio of surface intensity with and without 9-cis-retinal. All positions carry equal weight. Baseline measurements were available for these variants.')
    y = block(y, 'What we held out',
              'Training included 653 substitutions at 47 positions. Testing included 102 substitutions at 74 different positions. The estimated gain was −0.0215, with a nominal 95% interval of −0.0459 to +0.0020. The interval also included zero when refitting the model in each resample.')
    y = block(y, 'A difference between panels limits transfer',
              'Intensity decreased for 549 of 653 substitutions in training and 4 of 102 in testing. The extended model predicted a decrease for 67. Selection, scale and ceiling effects could explain some of the error. The two studies share investigators.')
    y = block(y, 'Function remains the central question',
              'Only R135G could be matched quantitatively to the selected transducin activation assay. A higher rate constant coexisted with partial amplitude. The OCT-980 matrix is missing. The data support no clinical conclusion about this product.')
    end(y, 'Prioritize the final Chen Table S2, including the data dictionary, light and dark readings and abundance. Follow the earlier protocol and exclude entire positions from training. The draft requests have not been sent.')

    y = page(2, 'RNA AND CELL STATE', 'The CLRN1 signal changes with stage',
             'In RPGR organoids, the log₂ CLRN1 contrast in Müller glia changed from +1.396 on day 150 to −3.045 on day 200. The two annotation methods agree on direction on both days but select different cells.')
    y = chart(y, 'glia/rpgr.png',
              'Li et al., Figshare v5. Eight libraries, 65,101 cells after filtering and two nonisogenic lines. The overall STAT3 contrast includes changes in library composition.')
    y = block(y, 'Cell identity contributes to uncertainty',
              'On day 150, of 387 affected cells classified as Müller glia by either method, only 6 received both labels. Genotype and line coincide. RPGR, PRPF31 and RDH12 findings weaken the case for a uniform CLRN1 and STAT3 signature.')
    y = block(y, 'IDUA and the step missing from the protein assay',
              'Arg100Gly retained specific activity in a coding construct. In blood from one source, about 1.3% of reads from that allele showed canonical processing. Two healthy atlases showed no consistent enrichment of IDUA RNA in rods.')
    y = block(y, 'PROX1, the cell cycle and neuronal fate',
              'In the mice studied by Lee et al., cell cycle contrasts differed between designs. In rd10, the mean acuity difference declined from +0.1223 at P35 to +0.0017 at P60. Measurements remain incompletely linked to individual animals.')
    end(y, 'Seek replication by line and stage. For IDUA, compare allelic processing and lysosomal function in ocular tissue. For glia, distinguish neuronal fate, survival of existing cells and preservation of support.')

    y = page(3, 'ENERGY AND RECOVERY', 'Cell type changes the prediction',
             'In mouse P23H rods, lactate reduced the ATP sensor signal slope during aglycemia by about 32.5%. The prediction error using reference rods was 17.2 percentage points compared with 41.9 when pooling two cell classes.')
    y = chart(y, 'metabolism/tests.png',
              'Wögenstein and Feng. One condition held out per domain. Graph reading variability and simulation spread do not measure between-animal uncertainty.')
    y = block(y, 'Cone energetics remains an open question',
              'In whole RCS rat retina, NAD+ and ATP ratios were 2.225 and 1.488. The proportional prediction performed worse than persistence. In rd1 cones, the ATP/ADP sensor response changed direction with the medium. Joint measures of energy and function are missing.')
    y = block(y, 'Recovery requires evidence from functional tasks',
              'In two graft recipients, OCT persistence lacked a clear local functional gain. In the open-label PIONEER trial, 6 of 10 met a retrospective threshold with the device. Safety was the primary objective. One transient ocular event was severe.')
    y = block(y, 'What another researcher can verify',
              'The 33 prior tests and 24 new tests passed. A separate implementation reproduced RHO predictions and IDUA contrasts. RUSH2A access remains unauthorized. Prognostic utility at 48 months remains untested.')
    end(y, 'No purchase is warranted. Seek authorized access to the supplements and cohort. The next metabolic comparison requires cones from the same system, with substrate, redox status, ATP and function linked to each experimental unit.')
    pdf.save()
