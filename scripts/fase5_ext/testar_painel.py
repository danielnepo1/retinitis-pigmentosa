"""Navegação offline e presença das edições anteriores."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

def check(browser,width):
    page = browser.new_page(viewport={'width':width,'height':930},offline=True)
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r: errors.append(r.url))
    page.set_default_timeout(4000)
    page.set_content((Path(__file__).resolve().parents[2]/'Painel-fase5.html').read_text())
    def fit():
        assert not errors,errors
        assert page.evaluate('document.documentElement.scrollWidth') <= width
    fit()
    assert '0,976' in page.inner_text('#cxValores') and '0,010' in page.inner_text('#cxValores')
    for i,count in enumerate((34,23,23)):
        page.select_option('#cxPainel',index=i)
        assert page.locator('#cxTroca option').count() == count
        page.select_option('#cxTroca',index=count-1)
        fit()
    page.select_option('#cxModelo',index=4)
    assert '0,449' in page.inner_text('#cxErros')
    page.locator('#cxMecanismos > summary').click()
    assert page.locator('#cxPercurso option').count() == 15
    page.select_option('#cxPercurso',index=14)
    assert 'algébricos' in page.inner_text('#cxEtapas')
    page.locator('#cxInventario > summary').click()
    total = 0
    assert page.locator('#cxEstado option').count() == 6
    for i in range(6):
        page.select_option('#cxEstado',index=i)
        n = page.locator('#cxItem option').count()
        total += n
        page.select_option('#cxItem',index=n-1)
        assert page.inner_text('#cxResultado')
        fit()
    assert total == 70
    page.locator('#cont5 > summary').click()
    page.locator('#fase5 > summary').click()
    assert '0,4213' in page.inner_text('#achado5')
    page.locator('#tema').click()
    fit()
    print(width,'px · seletores, seis filtros, 70 itens, 15 percursos e painel anterior OK')
    page.close()

if __name__=='__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        print(b.version)
        for w in (390,1280):
            check(b,w)
        b.close()
