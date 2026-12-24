"""Teste de navegação local em Chromium. Requer Playwright e Chromium."""
import shutil
from playwright.sync_api import sync_playwright
from pathlib import Path

def check(browser,w):
    page=browser.new_page(viewport={'width':w,'height':900},offline=True)
    page.set_default_timeout(3500)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda req:errors.append(req.url))
    page.set_content((Path(__file__).resolve().parents[1]/'Painel.html').read_text())
    def fit():
        assert not errors,errors
        assert page.evaluate('document.documentElement.scrollWidth')<=w
    def tab(i):
        page.locator('[data-tab="'+str(i)+'"]').click()
    fit()
    assert '253 opções' in page.locator('#total').text_content()
    page.locator('.mapCard select').select_option(index=1)
    assert 'H02' in page.locator('.focus h2').text_content()
    page.locator('.cols').get_by_text('CLRN1',exact=True).click()
    page.locator('.focus button').click()
    assert page.locator('article h2').text_content()=='CLRN1'
    page.locator('article summary').first.click()
    assert 'Müller' in page.locator('article details').first.text_content()
    fit()
    tab(0)
    assert page.locator('article').count()==12
    page.locator('#prox').click()
    assert '13 a 24' in page.locator('#total').text_content()
    page.locator('#ant').click()
    for i,q,result in [
        (0,'E36','jCell'),(1,'FSD1L','FSD1L'),(2,'NCT05537220','N-acetylcysteine'),
        (2,'NCT02851797','Duchenne'),(3,'28712537','voretigene'),(3,'38508835','givinostat'),
        (4,'H02','Resposta da glia'),(5,'Metformina','Metformina'),(6,'Parkinson','Parkinson'),
        (7,'SARM1','SARM1'),(8,'XIRIUS','RPGR'),(9,'41992230','41992230')]:
        tab(i)
        page.locator('#q').fill(q)
        assert result.lower() in page.locator('article h2').first.text_content().lower(),(w,i,q,result)
        if i in (1,2,4,7):page.locator('article summary').first.click()
        if i==7:page.locator('article summary').last.click()
        fit()
        page.locator('#limpar').click()
        page.locator('#f').select_option(index=1)
        assert page.locator('article').count()>0
    tab(9)
    page.locator('#q').fill('inexistente99999')
    assert page.locator('article').count()==0
    page.locator('#limpar').click()
    page.locator('#tema').click()
    page.locator('#maior').click()
    fit()
    print(w,'px · 10 coleções, mapa, filtros e contraste OK')
    page.close()

if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        for width in (1280,375):check(b,width)
        b.close()
