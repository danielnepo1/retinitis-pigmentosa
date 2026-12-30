"""Headless usability scenarios for the live and standalone educational readers.

These are synthetic interactions, never volunteer results. Run from the repository
root with python -B tests/consultation/browser.py. Playwright and Chromium required.
"""
import argparse
from http.server import ThreadingHTTPServer
from pathlib import Path
import shutil
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from retina_matrix.server import Handler
from scripts.consultation_export import build


class Quiet(Handler):
    def log_request(self, *args):
        pass


def read_aloud(page):
    page.locator(".listen").click()
    expect(page.locator("dialog")).to_contain_text("Transcript")
    expect(page.locator("audio")).not_to_have_js_property("currentTime", 0, timeout=5000)
    page.keyboard.press("Escape")
    expect(page.locator("dialog")).not_to_be_visible()


def guides(page, portable):
    find = page.locator
    expect(find("h1")).to_contain_text("Understanding")
    expect(find(".card")).to_have_count(3)
    for part in ("iris", "retina", "nerve"):
        find("[data-eye=" + part + "]").click()
        expect(find("dialog")).to_contain_text("Not to scale")
        page.keyboard.press("Escape")
    read_aloud(page)
    find(".access").click()
    for pref in ["large", "contrast"]:
        find("[data-pref=" + pref + "]").click()
    page.keyboard.press("Escape")
    find('[data-save="vision"]').click()
    expect(find('[data-save="vision"]')).to_have_attribute("aria-pressed", "true")
    find('.hero a[href="#guides"]').click()
    expect(find("#guides")).to_be_focused()
    find('[data-action="present"]').click()
    find('[data-show="vision"]').click()
    expect(find("dialog")).to_contain_text("bus number")
    page.keyboard.press("ArrowRight")
    expect(find("dialog")).to_contain_text("Rods")
    page.keyboard.press("ArrowRight")
    find("dialog a").click()
    expect(find("h1")).to_contain_text("night")
    tests = (("vision", "task", 3), ("genetics", "result", 4), ("treatment", "trial", 2))
    for guide, kind, count in tests:
        # The fragment changes before its hashchange handler updates both headings.
        expect(find(f'[data-kind="{kind}"][data-choice="0"]')).to_be_visible()
        expect(find("main h1")).to_have_text(find("#print h2").text_content())
        expect(find(".case-evidence a").first).to_have_attribute("target", "_blank")
        read_aloud(page)
        for n in range(count):
            btn = find(f'[data-kind="{kind}"][data-choice="{n}"]')
            btn.click()
            expect(btn).to_have_attribute("aria-pressed", "true")
            expect(find(f'[data-kind="{kind}"][aria-pressed="true"]')).to_have_count(1)
        if guide == "vision":
            expect(find(".output")).to_contain_text("Dark adaptation")
        elif guide == "genetics":
            expect(find(".output").first).to_contain_text("does not rule out")
            for gene in ("USH2A", "RPGR", "RPE65", "RHO"):
                page.get_by_role("button", name=gene, exact=True).click()
                expect(find(".output").nth(1)).to_contain_text(gene)
            find('[data-action="present"]').click()
            find('[data-action="next"]').click()
            expect(find("dialog")).to_contain_text("Uncertain")
            find('[data-action="prev"]').click()
            expect(find("dialog")).to_contain_text("1 of 3")
            page.keyboard.press("Escape")
        else:
            expect(find(".output")).to_contain_text("was not met")
            find(".output summary").click()
            expect(find(".output")).to_contain_text("3/8")
            assert "38423215" in find(".output a").first.get_attribute("href")
            expect(find(".reveal").first).not_to_be_visible()
            find(".lesson").first.locator('[data-answer="1"]').click()
            expect(find(".reveal").last).to_contain_text("6 of 16")
            expect(find(".reveal").first).to_contain_text("0 of 16")
        q = find(".quiz").last
        q.locator('[data-answer="0"]').click()
        expect(q).to_contain_text("Take another look")
        q.locator('[data-answer="' + q.get_attribute("data-correct") + '"]').click()
        expect(q).to_contain_text("That’s right")
        find('[data-action="share"]').click()
        if portable:
            expect(find("dialog")).to_contain_text("offline")
        else:
            expect(find("#qr svg")).to_be_visible()
            expect(find("dialog input")).to_have_value(page.url.split("?")[0].split("#")[0] + "#" + guide)
        page.keyboard.press("Escape")
        page.emulate_media(media="print")
        expect(find("#print")).to_be_visible()
        expect(find("#main")).to_be_hidden()
        page.emulate_media(media="screen")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        find(".next").click()
        expect(find("h1")).not_to_have_text("")
    find(".breadcrumb a").click()
    expect(find(".cards")).to_be_visible()
    if find(".mobile-toggle").is_visible():
        find(".mobile-toggle").click()
        expect(find('nav a[href="#home"]')).to_be_focused()
    find(".nav-link").click()
    find('nav a[href="#saved"]').click()
    expect(find(".cards .card")).to_have_count(1)
    find(".bookmark").click()
    expect(find(".cards .card")).to_have_count(0)
    find("footer a[href='#about']").click()
    find('button[data-action=clear]').click()
    assert not page.evaluate("document.documentElement.classList.contains('large')")
    find('header .wordmark').click()
    expect(find(".hero")).to_be_visible()


def run(browser, url, portable, width, audit):
    page = browser.new_page(viewport=dict(width=width, height=870), reduced_motion="reduce")
    page.set_default_timeout(5500)
    errors = []
    requests = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.on("request", lambda r: requests.append(r.url) if r.url.startswith("http") else None)
    if portable:
        page.context.set_offline(True)
        page.set_content(build())
    else:
        if audit:
            page.add_init_script(path=audit)
        page.goto(url + "/?discard=this", wait_until="networkidle")
    guides(page, portable)
    if portable:
        assert not requests, requests
    else:
        assert not any("/v4/" in r or "/v3/" in r or "/api/" in r for r in requests)
        if audit:
            for route in ["home", "genetics", "vision", "treatment", "research", "about", "saved"]:
                page.evaluate("(r)=>location.hash=r", route)
                expect(page).to_have_url(url + "/?discard=this#" + route)
                page.wait_for_timeout(120)
                problems = page.evaluate("""async () => (await axe.run(document, {runOnly: {
                    type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']
                    }})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])""")
                assert not problems, (route, problems)
        page.goto(url + "/#research")
        page.locator('a[href="#discovery"]').click()
        expect(page.locator("#topnav a.current")).to_have_text("Discovery", timeout=15000)
        expect(page.locator(".ds-verdict")).to_contain_text("REFUTED", timeout=15000)
        page.locator("header .brand").click()
        expect(page.locator(".hero")).to_be_visible()
    assert not errors, errors
    print("PASS", "portable" if portable else "hosted", width, "px", flush=True)
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axe", type=Path, help="Optional local axe-core script for WCAG checks")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", 0), Quiet) as http, sync_playwright() as pw:
        http.auth = None
        http.suite = None
        http.store = None
        Thread(target=http.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        for offline in [False, True]:
            for size in [320, 1280]:
                run(browser, f"http://127.0.0.1:{http.server_port}", offline, size, args.axe)
        browser.close()
        http.shutdown()
