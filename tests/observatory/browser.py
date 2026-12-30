"""Exercise the live read-only Matrix route and the same view disconnected."""
from http.server import ThreadingHTTPServer
from pathlib import Path
import shutil
import json
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from retina_matrix.server import Handler, Suite, release
from scripts.observatory_export import build


class Quiet(Handler):
    def log_request(self, *args):
        pass


def exercise(browser, url, width, offline=False):
    page = browser.new_page(viewport={"width": width, "height": 860}, is_mobile=width < 500,
                            has_touch=width < 500)
    page.set_default_timeout(5500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: errors.append(r.url) if offline and r.url.startswith("http") else None)
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    loc = page.locator

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, page.url)

    def click(kind, value):
        loc(f'[data-{kind}="{value}"]').first.click()
        fits()

    def choose(name, value):
        loc(f'[data-select="{name}"]').select_option(value)
        fits()

    try:
        if offline:
            page.context.set_offline(True)
            page.set_content(url.read_text(encoding="utf-8"), wait_until="load")
        else:
            page.goto(url)
        expect(loc(".ob-subject h2")).to_have_text("GNAT2")
        fits()
        if not offline:
            expect(loc('#topnav a.current')).to_have_text("Observatory")
        click("part", "G")
        expect(loc(".ob-subject h2")).to_have_text("Microglia")
        if width < 500:
            expect(loc(".ob-subject h2")).to_be_in_viewport()
            click("diagram","back")
            expect(loc(".ob-plate")).to_be_in_viewport()
        choose("layer", "Outer nuclear layer")
        choose("part", "lysosome")
        expect(loc(".ob-subject h2")).to_have_text("Lysosome")
        page.get_by_label("Find gene or structure").fill("rdcvf")
        page.get_by_label("Find gene or structure").press("Enter")
        expect(loc(".ob-subject h2")).to_have_text("NXNL1")
        page.get_by_label("Find gene or structure").fill("RdCVF & RdCVFL")
        page.get_by_label("Find gene or structure").press("Enter")
        expect(loc(".ob-subject h2")).to_have_text("NXNL1")
        click("gene", "RHO")
        click("record", "RHO-PAIRS")
        expect(loc("dialog")).to_contain_text("9 of 23")
        loc('dialog [data-cite="30514708"]').click()
        expect(loc('dialog a[href="https://pubmed.ncbi.nlm.nih.gov/30514708/"]')).to_be_visible()
        page.keyboard.press("Escape")
        click("tab","Mechanisms")
        for i in range(1,6):
            click("hyp", "H" + str(i))
            expect(loc(".ob-node")).to_have_count(7)
            click("node", "alternative")
            assert loc(".ob-edges > path").count() >= 7
            expect(loc(".ob-edges-text")).to_contain_text("Rival pathway")
        click("tab","Expression")
        choose("rule", "strict")
        expect(loc(".ob-heat")).to_contain_text("No coverage")
        choose("rule", "alternate")
        expect(loc(".ob-heat")).not_to_contain_text("No coverage")
        click("dataset","human")
        choose("human", "NXNL1")
        expect(loc(".ob-view")).to_contain_text("209.37 CPM")
        click("dataset","regional")
        expect(loc(".ob-view")).to_contain_text("−2.585")
        click("tab","Compare")
        expect(loc('[data-select="left"]')).to_have_value("D03")
        expect(loc('[data-select="right"]')).to_have_value("OBS-D03-1")
        click("issue","immune")
        expect(loc(".ob-compare")).to_contain_text("gasdermin")
        choose("left","D03")
        choose("right","TREM-RNA")
        expect(loc(".ob-warn")).to_contain_text("GSE183206")
        click("tab","Virtual lab")
        loc("[data-weight]").press("Home")
        expect(loc("#weight-now")).to_have_text("0%")
        loc("[data-weight]").press("End")
        expect(loc("#weight-result")).to_contain_text("−0.768")
        click("experiment","H3")
        expect(loc(".ob-view dd").last).to_have_text("−1.000")
        choose("demonstration", "hidden")
        expect(loc(".ob-view dd").first).to_have_text("−1.000")
        expect(loc(".ob-view dd").last).to_have_text("0.000")
        choose("demonstration", "identity")
        expect(loc(".ob-view dd").first).to_have_text("0.000")
        click("experiment","D02")
        expect(loc(".ob-view")).to_contain_text("zero possible")
        choose("scenario","0")
        click("experiment","D01")
        expect(loc(".ob-view")).to_contain_text("2.015")
        click("experiment","RHO")
        choose("variant","P23H")
        expect(loc(".ob-scatter circle")).to_have_count(34)
        click("experiment","time")
        expect(loc(".ob-view")).to_contain_text("crossover")
        choose("time","PROX1")
        expect(loc(".ob-view")).to_contain_text("0.1223")
        click("tab","Studies")
        loc("[data-query]").fill("42288845")
        expect(loc("#ob-results .ob-list button")).to_have_count(2)
        click("filter","Shared")
        click("record","TREM-RNA")
        expect(loc("dialog")).to_contain_text("GSE183206")
        loc("[data-close]").click()
        if offline:
            with page.expect_download() as captured:
                loc('.ob-box [data-json="atlas"]').click()
            packet = json.loads(captured.value.path().read_text())
            assert packet["clinical_n"] == 0 and len(packet["genes"]) == 33
            click("filter", "All")
            loc("[data-query]").fill("")
            for row in packet["evidence"]:
                click("record", row["id"])
                expect(loc("dialog h2")).to_have_text(row["question"])
                for pointer in row["links"]:
                    if pointer.startswith("EGAS"):
                        expect(loc(f'dialog a[href="https://ega-archive.org/studies/{pointer}"]')).to_have_count(1)
                expect(loc('dialog a[href*="undefined"]')).to_have_count(0)
                loc("[data-close]").click()
            click("tab","Atlas")
            for gene in packet["genes"]:
                choose("gene", gene)
                expect(loc(".ob-subject h2")).to_have_text(gene)
            for name in ("part", "layer"):
                menu = loc(f'[data-select="{name}"]')
                for title in menu.locator("option").all_text_contents()[1:]:
                    menu.select_option(label=title)
                    expect(loc(".ob-subject h2")).to_have_text(title)
                    fits()
        else:
            loc('#topnav a[href="#discovery"]').click()
            expect(loc("#topnav .current")).to_have_text("Discovery")
            loc('#topnav a[href="#observatory"]').click()
            expect(loc(".ob-subject h2")).to_have_text("GNAT2")
        assert not errors, errors
        print("PASS", width, "offline" if offline else "Matrix")
    finally:
        page.close()


def main():
    with TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), Quiet) as srv:
        srv.auth = srv.store = None
        srv.suite = Suite(release.Sources())
        offline = Path(tmp)/"atlas.html"
        offline.write_bytes(build())
        Thread(target=srv.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{srv.server_port}/#observatory"
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=shutil.which("chromium"))
                for width in (390, 1440):
                    exercise(browser, url, width)
                exercise(browser, offline, 320, offline=True)
                browser.close()
        finally:
            srv.shutdown()
            srv.suite.pool.shutdown()


if __name__ == "__main__":
    main()
