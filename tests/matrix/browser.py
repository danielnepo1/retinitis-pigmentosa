"""Optional UI check on a temporary local server, with and without WebGL."""

import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
from time import monotonic, sleep
from urllib.request import urlopen

from playwright.sync_api import sync_playwright, expect


def exercise(p, address, original, mobile):
    args = ["--disable-webgl"] if mobile else ["--enable-unsafe-swiftshader"]
    browser = p.chromium.launch(executable_path=shutil.which("chromium"), args=args)
    try:
        page = browser.new_page(viewport={"width": 390 if mobile else 1440, "height": 965})
        page.set_default_timeout(30000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda resp: errors.append(resp.url) if resp.status >= 400 else None)
        ref = page.locator
        page.goto(address + "/#anatomy")
        expect(ref("#layers button")).to_have_count(5)
        expect(ref("#mesh")).to_have_attribute("data-mode", "canvas" if mobile else "webgl2")
        expect(ref("#cutLabel")).to_have_text("10 of 19")
        expect(ref("#tag0")).to_have_text("OCT + CONSENSUS" if original else "CONSENSUS")
        ref("#graph0").press("ArrowRight")
        for i in range(3):
            expect(ref("#read" + str(i))).to_contain_text("261–264")
        ref("#slices summary").click()
        expect(ref("#sliceScores button")).to_have_count(9)
        ref("#sliceScores button").nth(4).click()
        expect(ref("#cutNote")).to_contain_text("Intergrader difference")
        ref("#mesh canvas").press("ArrowLeft")
        ref("#in").click()
        ref("#reset").click()
        ref("#layers button").nth(1).click()
        expect(ref("#layers button").nth(1)).to_have_attribute("aria-pressed", "true")
        ref("#display button").last.click()
        expect(ref("#layers")).to_contain_text("Thickness error")
        ref("#reveal").click()
        expect(ref("#read2")).to_contain_text("Reveal")
        ref("#cut").press("ArrowRight")
        expect(ref("#cutLabel")).to_have_text("12 of 19")
        ref("#reveal").click()
        ref("#display button").first.click()
        ref("#method").select_option("linear")
        expect(ref("#tag1")).to_have_text("LINEAR")
        if original:
            ref("#volume").select_option("V20")
            expect(ref("#cut")).to_be_enabled()
            for mode in ["auto", "paired"]:
                ref("#origin").select_option(mode)
                expect(ref("#layers button")).to_have_count(2)
                expect(ref("#cut")).to_be_enabled()
            expect(ref("#guide")).to_contain_text("Exploratory")
            ref("#volume").select_option("avg")
            expect(ref("#layers button")).to_have_count(5)
        expect(ref("#origin")).to_be_disabled()
        with page.expect_download() as event:
            ref("#actions a").click()
        assert json.loads(event.value.path().read_bytes())["hidden"] == 255
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        for name in ["rho", "energy", "function", "tissues", "progression", "validation"]:
            ref(f'nav a[href="#{name}"]').click()
            expect(ref("h1")).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), name
            if name == "rho":
                ref("#models button").nth(1).click()
                expect(ref("#points circle")).to_have_count(74)
            if name == "energy":
                before = ref("#sample").inner_text()
                ref("#conditions button").last.click()
                assert before != ref("#sample").inner_text()
                ref("#timeRange").press("ArrowRight")
            if name == "progression":
                expect(ref("main")).to_contain_text("F1")
        expect(ref(".jobs .job")).to_have_count(7)
        expect(ref("[data-run]")).to_have_count(7 if original else 4)
        key = "erg" if original else "tissue"
        ref(f'[data-run="{key}"]').click()
        expect(ref(f'[data-job="{key}"]')).to_have_text("Reproduced", timeout=45000)
        ref('nav a[href="#scientist"]').click()
        expect(ref("h1")).to_have_text("Scientist Studies")
        expect(ref('a[href$="/matrix/guide/SCIENTIST_V4.md"]')).to_be_visible()
        guide = page.request.get(address.rstrip("/") + "/matrix/guide/SCIENTIST_V4.md")
        assert guide.ok and guide.body() == Path("docs/matrix/SCIENTIST_V4.md").read_bytes()
        expect(ref(".study-grid")).to_contain_text("Refuted")
        expect(ref(".study-grid")).to_contain_text("Next wet lab experiment")
        expect(ref(".uncertainty").first).to_contain_text("95% CI")
        expect(ref(".study [data-run]")).to_have_count(0)
        ref(".study summary").first.click()
        expect(ref(".study code").first).to_contain_text("SHA-256")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        with page.expect_download() as event:
            ref('[download="matrix-studies.json"]').click()
        assert len(json.loads(event.value.path().read_bytes())["published"]) >= 3
        ref('nav a[href="#discovery"]').click()
        expect(ref(".ds-verdict")).to_contain_text("REFUTED")
        expect(ref(".ds-chart")).to_contain_text("−0.276")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        with page.expect_download() as event:
            ref('[download="discovery.json"]').click()
        dossier = json.loads(event.value.path().read_bytes())
        assert dossier["result"]["eligible"] is False
        assert dossier["single_cell"]["sensitivity"]["cone"]["complete"] is False
        ref(".ds-grid details").nth(1).locator("summary").click()
        expect(ref(".ds-grid")).to_contain_text("0.270")
        ref('button[value="cycle3"]').click()
        expect(ref(".c3-capture")).to_contain_text("0.293")
        ref(".c3 select").first.select_option("strict")
        expect(ref(".c3-capture")).to_contain_text("Cones unavailable")
        ref(".c3 select").first.select_option("without_primary_rods_or_mixed")
        expect(ref(".c3-capture")).to_contain_text("0.215")
        ref(".c3 input").press("End")
        expect(ref(".c3 output")).to_contain_text("3.471184")
        ref(".c3-design button").last.click()
        expect(ref(".c3")).to_contain_text("All five example patterns separate")
        ref(".c3 select").last.select_option("C3-H04")
        ref(".c3-path button").last.press("Enter")
        expect(ref(".c3")).to_contain_text("active molecule")
        ref(".c3 summary").first.click()
        expect(ref(".c3 details").first).to_contain_text("R − C −0.158")
        expect(ref(".c3-wide details")).to_have_count(16)
        ref(".c3-wide summary").first.click()
        expect(ref(".c3-wide details").first).to_contain_text("OCT on separate littermates")
        for width in (320, 390, 1280, 1440):
            page.set_viewport_size({"width": width, "height": 965})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
        page.set_viewport_size({"width": 390 if mobile else 1440, "height": 965})
        ref('button[value="cells"]').click()
        expect(ref(".ds-effect")).to_contain_text("−0.870")
        expect(ref(".ds-caution")).to_contain_text("167 of 167")
        ref(".ds-grid select").select_option("strict")
        expect(ref(".ds-effect")).to_contain_text("Cones unavailable")
        expect(ref(".ds-effect")).to_contain_text("−0.674")
        ref(".ds-grid select").select_option("assignment")
        expect(ref(".ds-effect")).to_contain_text("−0.503")
        ref(".ds-grid select").select_option("scaling")
        expect(ref(".ds-effect")).to_contain_text("−0.877")
        ref(".ds-grid .btn").first.click()
        expect(ref(".ds-effect")).to_contain_text("7 rd10")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        ref('button[value="composition"]').click()
        expect(ref(".ds-grid")).to_contain_text("BLOCKED")
        expect(ref(".ds-grid output")).to_contain_text("−0.500")
        ref(".ds-grid input").last.press("ArrowRight")
        expect(ref(".ds-grid output")).to_contain_text("−0.550")
        ref(".ds-grid summary").first.click()
        expect(ref(".ds-grid")).to_contain_text("OCT used other littermates")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        ref('button[value="atlas"]').click()
        ref(".ds-grid select").first.select_option("G")
        ref(".ds-grid select").nth(1).select_option("E12")
        expect(ref(".ds-grid")).to_contain_text("Engulfing viable rods")
        ref(".ds-grid select").nth(1).select_option("E13")
        expect(ref(".ds-grid")).to_contain_text("Clearing apoptotic cells")
        ref(".ds-grid select").first.select_option("proteins")
        expect(ref(".ds-grid canvas")).to_be_visible()
        ref(".ds-grid input").press("ArrowRight")
        expect(ref(".ds-grid")).to_contain_text("Pro23")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        ref('button[value="priorities"]').click()
        expect(ref(".ds-event")).to_have_count(10)
        expect(ref(".ds-event").nth(6)).to_contain_text("D03 · REPORTED")
        expect(ref(".ds-event").last).to_contain_text("D04 · REPORTED")
        ref(".ds-grid summary").first.click()
        ref(".ds-grid details").first.locator("button").click()
        expect(ref(".ds-grid")).to_contain_text("Q08")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        ref('nav a[href="#origins"]').click()
        expect(ref(".origins-grid article")).to_have_count(5)
        expect(ref(".origins-grid li")).to_have_count(15)
        expect(ref("h1")).to_have_text("Causal Investigation")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        # Old clients and cached cards can still use the original field names.
        page.route("**/v4/origins", lambda route: route.continue_(
            headers={**route.request.headers, "x-retina-english": "1"}
        ))
        page.goto(address + "/#origens")
        page.wait_for_url(address + "/#origins")
        expect(ref(".origins-grid article")).to_have_count(5)
        expect(ref(".origins-grid li")).to_have_count(15)
        expect(ref(".origins-grid h3").first).to_have_text("Does adequate trafficking ensure RHO function?")
        ref(".exit").click()
        page.wait_for_url(address + "/v2")
        expect(ref("main")).to_contain_text("RHO trafficking and function")
        assert not errors, errors
        print(
            "OK",
            "mobile Canvas" if mobile else "desktop WebGL",
            "originals" if original else "aggregates",
        )
    finally:
        browser.close()


def main():
    root = Path(__file__).resolve().parents[2]
    paths = {"OCT5K_ZIP": "--oct-zip", "RASTI_ROOT": "--originals", "ERG_FILE": "--erg-file"}
    with sync_playwright() as p:
        for mobile in [True, False]:
            with tempfile.TemporaryDirectory() as folder, socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                host, port = sock.getsockname()
                sock.close()
                address = f"http://{host}:{port}"
                original = not mobile and all(os.getenv(k) for k in paths)
                args = [
                    sys.executable,
                    "-m",
                    "retina_matrix",
                    "serve",
                    "--home",
                    folder,
                    "--port",
                    str(port),
                ]
                if original:
                    for k, v in paths.items():
                        args.extend([v, str(Path(os.environ[k]).resolve())])
                env = {k: v for k, v in os.environ.items() if k != "RETINA_AUTH" and k not in paths}
                with subprocess.Popen(
                    args, cwd=root, env=env, start_new_session=True, stderr=subprocess.DEVNULL
                ) as process:
                    try:
                        start = monotonic()
                        while True:
                            if process.poll() is not None or monotonic() - start > 20:
                                raise RuntimeError("Server unavailable")
                            try:
                                with urlopen(address + "/v3/status", timeout=5) as response:
                                    assert json.load(response)["images"] == original
                                break
                            except OSError:
                                sleep(0.1)
                        exercise(p, address, original, mobile)
                    finally:
                        if process.poll() is None:
                            os.killpg(process.pid, signal.SIGTERM)


if __name__ == "__main__":
    main()
