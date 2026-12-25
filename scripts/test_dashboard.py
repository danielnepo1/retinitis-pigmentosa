"""Local navigation test with Playwright and Chromium."""
import shutil
from playwright.sync_api import sync_playwright
from pathlib import Path

def check(browser,w):
    page=browser.new_page(viewport={'width':w,'height':900},offline=True)
    page.set_default_timeout(3500)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda req:errors.append(req.url))
    page.set_content((Path(__file__).resolve().parents[1]/'Dashboard.html').read_text())
    def fit():
        assert not errors,errors
        assert page.evaluate('document.documentElement.scrollWidth')<=w
    def tab(i):
        page.locator('[data-tab="'+str(i)+'"]').click()
    fit()
    assert '253 options' in page.locator('#total').text_content()
    page.locator('.mapCard select').select_option(index=1)
    assert 'H02' in page.locator('.focus h2').text_content()
    page.locator('.cols').get_by_text('CLRN1',exact=True).click()
    page.locator('.focus button').click()
    assert page.locator('article h2').text_content()=='CLRN1'
    page.locator('article summary').first.click()
    assert 'Müller' in page.locator('article details').first.text_content()
    fit()
    page.locator('#phase5 > summary').click()
    assert '0.4213' in page.locator('#finding5').text_content()
    count = 0
    for option in ('Preservation', 'Regeneration', 'Alternative route'):
        page.locator('#obj5').select_option(option)
        for index in range(page.locator('#study5 option').count()):
            page.locator('#study5').select_option(index=index)
            assert page.locator('#links5 li').count() == 5
            assert len(page.locator('#finding5').text_content()) > 60
            count += 1
            fit()
    assert count == 8
    page.locator('#phase5 > details > summary').click()
    assert 'Dataset S2' in page.locator('#list5').text_content()
    n = 0
    for i in range(6):
        page.locator('#filter5').select_option(index=i)
        n += page.locator('#list5 details').count()
        page.locator('#list5 summary').first.click()
        fit()
    assert n == 53
    page.locator('#phase5 > summary').click()
    print(w, 'px · Phase 5, eight mechanisms, 53 entries and six filters OK')
    page.locator('#phase3 > summary').click()
    def choose3(index):
        page.locator('#paths3 button').nth(index).click()
        fit()
    for option in ['Recovery','Correction of the cause','Preservation']:
        page.locator('#f3obj').select_option(option)
        fit()
    choose3(1)
    page.locator('#f3stage').select_option('early')
    page.locator('#f3kind').select_option('with cost')
    assert '40,000' in page.locator('#output3').text_content()
    page.locator('#f3id').select_option('H09+H10')
    page.locator('#f3stage').select_option('advanced')
    assert 'Interaction' in page.locator('#output3').text_content()
    page.locator('#f3kind').select_option('null')
    assert page.locator('#output3 tr').last.locator('td').last.text_content()=='0'
    choose3(2)
    assert page.locator('#f3gene option').count()==96
    assert '256 positions' in page.locator('#output3').text_content()
    page.locator('#f3gene').select_option('RNU4-2')
    assert 'Fewer than ten' in page.locator('#output3').text_content()
    assert 'noncoding RNA' in page.locator('#output3').text_content()
    page.locator('#f3gene').select_option('USH2A')
    assert page.locator('.hist button').count()==10
    page.locator('.hist button').first.click()
    fit()
    choose3(3)
    page.locator('#f3panel').select_option('7')
    page.locator('#f3group').select_option('holdout')
    assert 'Grantham' in page.locator('#output3').text_content()
    fit()
    page.locator('#phase3 > summary').click()
    tab(0)
    assert page.locator('article').count()==12
    page.locator('#next').click()
    assert '13 to 24' in page.locator('#total').text_content()
    page.locator('#previous').click()
    for i,q,result in [
        (0,'E36','jCell'),(1,'FSD1L','FSD1L'),(2,'NCT05537220','N-acetylcysteine'),
        (2,'NCT02851797','Duchenne'),(3,'28712537','voretigene'),(3,'38508835','givinostat'),
        (4,'H02','Glial and photoreceptor responses'),(5,'Metformin','Metformin'),(6,'Parkinson','Parkinson'),
        (7,'SARM1','SARM1'),(8,'XIRIUS','RPGR'),(9,'41992230','41992230')]:
        tab(i)
        page.locator('#q').fill(q)
        assert result.lower() in page.locator('article h2').first.text_content().lower(),(w,i,q,result)
        if i in (1,2,4,7):page.locator('article summary').first.click()
        if i==7:page.locator('article summary').last.click()
        fit()
        page.locator('#clear').click()
        page.locator('#f').select_option(index=1)
        assert page.locator('article').count()>0
    tab(9)
    page.locator('#q').fill('notfound99999')
    assert page.locator('article').count()==0
    page.locator('#clear').click()
    page.locator('#topic').click()
    page.locator('#larger').click()
    fit()
    print(w,'px · Phase 3, 10 collections, map, filters and contrast OK')
    page.close()

if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        for width in (320,375,390,768,1024,1280,1440):check(b,width)
        b.close()
