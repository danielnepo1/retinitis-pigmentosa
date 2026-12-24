"""Imprime o relatório em Chromium e verifica margens, links e paginação."""
from pathlib import Path
import shutil, sys
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

folder=Path(__file__).resolve().parents[1]/'relatorios'
if sys.argv[1:]==['--fase3']:
    dest,source,count=folder/'Fase3.pdf',folder/'fase3.html',4
else:
    dest,source,count=folder/'Cruzamentos.pdf',folder/'cruzamentos.html',5
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.new_page(offline=True)
    page.emulate_media(media='print')
    page.set_content(source.read_text())
    spacing=page.evaluate("""Array.from(document.querySelectorAll("section")).map(s=>
      Math.round(s.querySelector('footer').getBoundingClientRect().top-
      s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom))""")
    print('Espaço antes do rodapé em px',spacing)
    assert len(spacing)==count and min(spacing)>5
    page.pdf(path=dest,prefer_css_page_size=True,print_background=True,tagged=True)
    browser.close()
pdf=PdfReader(dest)
assert len(pdf.pages)==count
for j,page in enumerate(pdf.pages,1):
    print(j,len(page.extract_text()),len(page.get('/Annots',[])))
    assert len(page.extract_text())>800 and len(page.get('/Annots',[]))>=3
