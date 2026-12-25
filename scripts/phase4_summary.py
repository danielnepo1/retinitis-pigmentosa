"""Rebuild the two-page Phase 4 summary from the archived text and RHO figure."""
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = A4
MARGIN = 44
AREA = WIDTH - 2 * MARGIN
INK, GREEN, GREY, PALE = '#102E3D', '#067665', '#405B68', '#EAF5F1'
for style, face in [('Body', 'DejaVuSans'), ('Bold', 'DejaVuSans-Bold'), ('Title', 'DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(style, f'/usr/share/fonts/truetype/dejavu/{face}.ttf'))


def text(y, value, size=10, color=INK, face='Body', *, pad=0, right=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont(face, size)
    assert pdfmetrics.stringWidth(value, face, size) <= AREA - 2 * pad, value
    if right:
        pdf.drawRightString(WIDTH - MARGIN, HEIGHT - y, value)
    else:
        pdf.drawString(MARGIN + pad, HEIGHT - y, value)


def paragraph(y, value, limit, size=10, color=INK, pad=0):
    for line in simpleSplit(value, 'Body', size, AREA - 2 * pad):
        assert y < limit, value
        text(y, line, size, color, pad=pad)
        y += 1.44 * size


def header(page, category):
    text(43, 'RETINITIS PIGMENTOSA   /   PHASE 4', 9, GREEN, 'Bold')
    text(43, category, 9, GREY, 'Bold', right=True)
    pdf.setStrokeColor(HexColor('#B7CFD0'))
    for y in [56, 779]:
        pdf.line(MARGIN, HEIGHT - y, WIDTH - MARGIN, HEIGHT - y)
    text(802, 'Dec 24, 2026   ·   Analysis revision be0c53d', 8.5, GREY)
    text(802, f'{page} / 2', 9, GREEN, 'Bold', right=True)


def section(y, heading, description, end):
    text(y, heading, 12, GREEN, 'Bold')
    paragraph(y + 19, description, end)


def main():
    global pdf
    pdf = Canvas(str(ROOT / 'reports/Phase4-summary.pdf'), pagesize=A4, invariant=1)
    pdf.setTitle('Retinitis pigmentosa | Phase 4 research summary')
    pdf.setAuthor('Retinitis Pigmentosa Research Library')
    pdf.setCreator('Retinitis Pigmentosa Research Library')
    header(1, 'EXECUTIVE SUMMARY')
    text(96, 'RHO prediction did not improve after', 23, INK, 'Title')
    text(124, 'separating background and deviation', 23, INK, 'Title')
    paragraph(154, 'Surface expression assay error barely changed. The primary question about light-induced signaling remains blocked because verified scores are unavailable.', 185, 11, GREY)
    pdf.setFillColor(HexColor(PALE))
    pdf.roundRect(MARGIN, HEIGHT - 262, AREA, 70, 6, fill=1, stroke=0)
    text(213, '119 substitutions   ·   86 positions   ·   Held-out position validation', 11, GREEN, 'Bold', pad=13)
    paragraph(232, 'MAE was 0.1081 for the single score and 0.1096 for background and deviation, in log₁₀ fluorescence units. With refitting in each resample, the difference is compatible with zero.', 255, 9.4, pad=13)
    img = ImageReader(str(ROOT / 'results/phase4/rho/performance.png'))
    w, h = img.getSize()
    pdf.drawImage(img, MARGIN, HEIGHT - 275 - AREA * h / w, AREA, AREA * h / w)
    paragraph(531, 'B combines position, topology and chemistry. M3 adds measured trafficking. S separates trafficking into positional background and substitution deviation. The chart shows nominal 95% intervals.', 560, 8.8, GREY)
    section(584, 'What this result supports', 'No evidence of a gain from decomposition in this comparison. The M3 minus S gain was −0.00154. The adjusted interval with fixed predictions was −0.00239 to −0.00075. With exploratory retraining, the interval was −0.00784 to +0.00589.', 649)
    paragraph(664, 'Trafficking was measured for the substitution itself. Manian had already used Roushar as a reference. This reanalysis does not test a previously unassayed variant or establish visual function or clinical benefit.', 712)
    paragraph(735, 'Data from Manian et al. · PMID 42525778 and Roushar et al. · PMID 35850308. Chart and calculations from the retinitis pigmentosa repository. The signaling question depends on Chen et al. · PMID 42961938.', 766, 8.6, GREY)
    pdf.showPage()
    header(2, 'EVIDENCE AND NEXT STEPS')
    text(96, 'Five research areas and their limits', 23, INK, 'Title')
    paragraph(126, 'All 33 tests passed in a clean copy. The checks address reproducibility and computational controls. Clinical validation remains outstanding.', 159, 11, GREY)
    sections = [
        ('RHO', 'Decomposition did not improve surface predictions. The primary signaling test remains blocked. Structural contacts showed no reliable gain.'),
        ('USH2A / RUSH2A', 'Access remains blocked. A protocol and synthetic tests are available, with no individual data or clinical estimates. Researcher eligibility needs clarification.'),
        ('Transcriptomics', 'The 18,553 cells after QC come from just 4 pools. At D285, CLRN1 contrasts were −0.329 in putative Müller glia and +0.254 in putative rods. Values are log₂[(MUT CPM + 1)/(WT CPM + 1)] with one pool per condition and time.'),
        ('Metabolism', 'The models conserve the proposed balances and allow exploration of hypotheses. Rates and reserves are assumed. RNA cannot calibrate flux, energy or human benefit.'),
        ('Recovery', 'Eight studies distinguish regeneration, transplantation, optogenetics and prostheses. Argus II favored the device-on condition in specific tasks, with losses and risks. These findings do not imply natural vision or general independence.'),
    ]
    for i, (heading, description) in enumerate(sections):
        y = 187 + 82 * i
        section(y, f'{i+1:02}   {heading}', description, y + 70)
    text(605, 'Three next steps', 13, INK, 'Bold')
    text(629, '1. Obtain Chen Table S2 and verify scale, reference and coverage.')
    text(646, '2. Clarify RUSH2A eligibility, access terms and ethical requirements.')
    text(663, '3. Seek additional lines and independent pools for RNA contrasts.')
    text(704, 'Key sources and data attribution', 10, GREEN, 'Bold')
    paragraph(723, 'RNA · Bellapianta et al., PMID 41595581. Metabolism · Xue et al., PMID 33847261, and Ozaki et al., PMID 32312889. RUSH2A · Miller et al., PMID 42986169. Recovery · Lee et al., PMID 40133314, Sahel et al., PMID 42842903, and da Cruz et al., PMID 27453256. Nonsystematic selection. See Phase 4 documents for additional sources and limitations.', 769, 8.5, GREY)
    pdf.showPage()
    pdf.save()


if __name__ == '__main__':
    main()
