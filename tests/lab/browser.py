"""Optional test with Playwright 1.62.0 and Chromium. Run from the root with PYTHONPATH=."""

from functools import partial
from types import SimpleNamespace
from pathlib import Path
from shutil import which
import tempfile
import threading
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

from retina_lab import server


def check(page, url, folder, width):
    page.set_default_timeout(4500)
    page.set_viewport_size({"width": width, "height": 844})
    page.goto(url)
    page.wait_for_selector(".hero")

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

    fits()
    page.click('button[data-id="Blocked"]')
    page.click('button[data-id="chen"]')
    assert "S02" in page.inner_text("dialog")
    page.keyboard.press("Escape")
    page.click(".hero button")
    for i, k in enumerate("AABC"):
        if i:
            page.click('nav a[href="#bench"]')
            page.click(f'button.card[data-id="{k}"]')
            page.click('dialog button[data-action="design"]')
        page.fill("#seed", str(width))
        if i == 1:
            page.fill("#strength", "0.15")
            page.select_option("#schedule", "0,2,4")
        assert page.input_value("#key") == k
        page.click('button[type="submit"]')
        page.wait_for_selector("#plot")
        fits()
        assert page.locator("#plot circle").count() > 0
        page.click('button[data-action="replay"]')
        page.wait_for_selector('#toast:has-text("Identical")')
        if i == 1:
            page.click('button[data-action="compare"]')
            page.wait_for_selector("#diff dl")
            assert "Trafficking" in page.inner_text("#diff")
        if i == 3:
            with page.expect_download() as downloaded:
                page.click("a[download]")
            path = folder / "test.zip"
            downloaded.value.save_as(path)
            with ZipFile(path) as z:
                assert z.testzip() is None and "manifest.json" in z.namelist()
    for k in "ABC":
        page.goto(url + "#analyses/" + k)
        page.wait_for_selector(f'button.active[data-id="{k}"]')
        assert page.locator(".bars strong").count() >= 4
        fits()
    for route in ("projects", "notebook", "experiments"):
        page.click(f'nav a[href="#{route}"]')
        page.wait_for_selector("h1")
        fits()
    print(f"PASS {width}px · A/A/B/C, replay, comparison, ZIP, analyses and navigation")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        folder = Path(tmp)
        server.s = SimpleNamespace(
            compare=server.s.compare,
            **{
                method: partial(getattr(server.s, method), store=folder)
                for method in ("run", "history", "read", "replay", "package")
            },
        )
        with server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as http:
            thread = threading.Thread(target=http.serve_forever, daemon=True)
            thread.start()
            browser = pw.chromium.launch(executable_path=which("chromium"))
            errors = []
            for width in [1440, 1024, 768, 390, 320]:
                page = browser.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)))
                check(page, f"http://127.0.0.1:{http.server_port}/", folder, width)
                page.close()
            browser.close()
            http.shutdown()
            assert not errors, errors
