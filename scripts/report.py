"""Print reports in Chromium and check margins, links and pagination."""
from pathlib import Path
import shutil, sys
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

folder=Path(__file__).resolve().parents[1]/'reports'
if sys.argv[1:]==['--summary']:
    dest,source,count=folder.parent/'Summary.pdf',folder.parent/'docs/summary.html',4
elif sys.argv[1:] in (['--fase3'], ['--phase3']):
    dest,source,count=folder/'Phase3.pdf',folder/'phase3.html',4
else:
    dest,source,count=folder/'Cross-study-analysis.pdf',folder/'cross-study-analysis.html',5
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(offline=True)
    page.emulate_media(media='print')
    html = source.read_text().replace('href="../', 'href="https://github.com/danielnepo1/retinose-pigmentar/blob/main/')
    page.set_content(html)
    spacing=page.evaluate("""Array.from(document.querySelectorAll("section")).map(s=>
      Math.round(s.querySelector('footer').getBoundingClientRect().top-
      s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom))""")
    print('Footer clearance in px',spacing)
    assert len(spacing)==count and min(spacing)>5
    page.pdf(path=dest,prefer_css_page_size=True,print_background=True,tagged=True)
    browser.close()
pdf=PdfReader(dest)
assert len(pdf.pages)==count
for j,page in enumerate(pdf.pages,1):
    print(j,len(page.extract_text()),len(page.get('/Annots',[])))
    assert len(page.extract_text())>800 and len(page.get('/Annots',[]))>=3
