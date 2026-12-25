"""Verify offline navigation and access to previous editions."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

def check(browser,width):
    page = browser.new_page(viewport={'width':width,'height':930},offline=True)
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r: errors.append(r.url))
    page.set_default_timeout(4000)
    page.set_content((Path(__file__).resolve().parents[2]/'Dashboard-phase5.html').read_text())
    def fit():
        assert not errors,errors
        assert page.evaluate('document.documentElement.scrollWidth') <= width
    fit()
    assert '0.976' in page.inner_text('#cxValues') and '0.010' in page.inner_text('#cxValues')
    for i,count in enumerate((34,23,23)):
        page.select_option('#cxPanel',index=i)
        assert page.locator('#cxVariant option').count() == count
        page.select_option('#cxVariant',index=count-1)
        fit()
    page.select_option('#cxModel',index=4)
    assert '0.449' in page.inner_text('#cxErrors')
    page.locator('#cxMechanisms > summary').click()
    assert page.locator('#cxPathway option').count() == 15
    page.select_option('#cxPathway',index=14)
    assert 'Algebraic' in page.inner_text('#cxSteps')
    page.locator('#cxInventory > summary').click()
    total = 0
    assert page.locator('#cxState option').count() == 6
    for i in range(6):
        page.select_option('#cxState',index=i)
        n = page.locator('#cxItem option').count()
        total += n
        page.select_option('#cxItem',index=n-1)
        assert page.inner_text('#cxResult')
        fit()
    assert total == 70
    page.locator('#cont5 > summary').click()
    page.locator('#phase5 > summary').click()
    assert '0.4213' in page.inner_text('#finding5')
    page.locator('#topic').click()
    fit()
    print(width,'px · selectors, six filters, 70 items, 15 pathways and previous dashboard OK')
    page.close()

if __name__=='__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        print(b.version)
        for w in (320,390,768,1024,1280,1440):
            check(b,w)
        b.close()
