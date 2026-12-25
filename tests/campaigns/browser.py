"""Teste opcional de integração. Execute python tests/campaigns/browser.py com Playwright e Chromium."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
from shutil import which
import signal
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
import time
from urllib.request import urlopen
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]


@contextmanager
def server(folder):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        host, port = sock.getsockname()
    url = f"http://{host}:{port}/"
    cli = [sys.executable, "-m", "retina_campaigns", "--home", str(folder / "home")]
    env = {k: v for k, v in os.environ.items() if k != "RETINA_AUTH"}
    with (
        TemporaryFile() as log,
        subprocess.Popen(
            [*cli, "serve", "--host", host, "--port", str(port)],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=log,
            start_new_session=True,
        ) as process,
    ):
        try:
            deadline = time.monotonic() + 20
            while process.poll() is None and time.monotonic() < deadline:
                try:
                    with urlopen(url + "v2/status", timeout=1) as response:
                        status = json.load(response)
                    if status["online"]:
                        assert not status["campaigns"]
                        break
                except OSError:
                    pass
                time.sleep(0.1)
            else:
                log.seek(0)
                raise RuntimeError("Falha ao iniciar o motor\n" + log.read().decode())
            yield url, cli
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=10)


def fits(page):
    overflow = page.evaluate("""() => {
        const doc = document.documentElement, dialog = document.querySelector('dialog[open]');
        return Math.max(doc.scrollWidth - innerWidth, dialog ? dialog.scrollWidth - dialog.clientWidth : 0);
    }""")
    assert overflow <= 1, (page.url, page.viewport_size, overflow)


def navigate(page, route):
    if page.locator(".menu").is_visible():
        page.click(".menu")
    link = page.locator(f'nav a[href="#{route}"]')
    link.click()
    expect(link).to_have_attribute("aria-current", "page")


def campaign(page, folder, cli):
    page.click('.top [data-action="new"]')
    page.select_option("#key", "A")
    page.fill("#limit", "4")
    page.fill("#replicas", "4")
    fits(page)
    page.click("#mission button[type=submit]")
    expect(page.locator("a[download]")).to_be_visible(timeout=60000)
    expect(page.locator('button[data-action="trial"]')).to_have_count(4)
    fits(page)
    page.locator('button[data-action="trial"]').last.click()
    expect(page.locator("dialog .chart")).to_be_visible()
    page.keyboard.press("Escape")
    with page.expect_download() as downloaded:
        page.click("a[download]")
    archive = folder / "campaign.zip"
    downloaded.value.save_as(archive)
    with ZipFile(archive) as z:
        assert z.testzip() is None
        data = json.loads(z.read("campaign.json"))
        uid = json.loads(z.read("audit.json"))["id"]
    assert page.url.endswith("#campanhas/" + uid)
    verified = json.loads(subprocess.check_output([*cli, "verify", str(archive)], cwd=ROOT, timeout=60))
    assert verified["checksum"] == data["checksum"] and verified["trials"] == 4
    page.click(f'a[href="#matrix/{uid}"]')
    return uid, data


def matrix(page, uid, data):
    expect(page.locator("#data")).to_have_value(uid)
    canvas = page.locator("#retina canvas[tabindex]")
    image = canvas.screenshot()
    page.press("#cut", "End")
    expect(page.locator("#cut")).to_have_value("5")
    assert canvas.screenshot() != image
    page.check("#regions")
    expect(page.locator("#region-note")).to_be_visible()
    expect(page.locator("#retina")).to_contain_text("19,504 CPM")
    expect(page.locator("#retina")).to_contain_text("42,179 CPM")
    expect(page.locator('[data-action="layer"][data-key="rpe"]')).to_have_attribute(
        "aria-pressed", "true"
    )
    page.click('[data-action="layer"][data-key="rods"]')
    expect(page.locator("#annotation")).to_contain_text("rodopsina")
    page.click('[data-action="reset"]')
    page.select_option("#simA", "0")
    page.select_option("#simB", "1")
    page.select_option("#obsA", "sinal")
    page.press("#time", "ArrowLeft")
    expect(page.locator("#retina [data-mode]")).to_have_attribute("data-time", "3")
    expect(page.locator("#readA h3")).to_have_text("Sinalização · τ = 3")
    expect(page.locator("#readB h3")).to_have_text("Tráfego · τ = 3")
    # As leituras apresentadas precisam corresponder à campanha exportada e reproduzida.
    for side, trial, channel in (("A", 0, "sinal"), ("B", 1, "trafego")):
        points = data["trials"][trial]["analysis"]["series"]
        expected = [r["mean"] for r in points if r["time"] == 3 and r["observable"] == channel]
        shown = page.locator(f"#read{side} tbody td:nth-child(2)").all_text_contents()
        assert len(shown) == len(expected) > 0
        for value, mean in zip(shown, expected, strict=True):
            assert abs(float(value.replace(",", ".")) - mean) <= 0.000051
    fits(page)


def review(page, uid, data, cli):
    navigate(page, "revisao")
    expect(page.locator("#choose")).to_have_value(uid)
    page.locator('[data-action="technical"]').first.click()
    proposal = next(p["proposal"] for p in data["report"]["proposals"] if p["status"] == "EXPLORATÓRIO")
    expect(page.locator("dialog pre")).to_contain_text(proposal)
    assert not page.locator('[data-action="approve"]').count()
    subprocess.run(
        [
            *cli,
            "review",
            uid,
            proposal,
            "technical",
            "--actor",
            "Teste A",
            "--note",
            "Parecer de teste",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=20,
    )
    page.reload()
    for action, note in [("approve", "Comparador de teste"), ("reject", "Rejeição de teste")]:
        page.locator(f'[data-action="{action}"]').first.click()
        page.fill("#decision [name=actor]", "Teste B")
        page.fill("#decision [name=note]", note)
        page.click("#decision button")
        expect(page.locator("main")).to_contain_text(note)
    fits(page)


def navigation(page):
    navigate(page, "descobertas")
    for key in "ACDB":
        button = page.locator(f'[data-action="evidence"][data-key="{key}"]')
        button.click()
        expect(button).to_have_class("active")
        expect(page.locator("main")).to_contain_text("F2 · Reanálise")
        fits(page)
    navigate(page, "biblioteca")
    page.fill("#query", "rodopsina")
    page.click("#search button")
    expect(page.locator("#results .article").first).to_be_visible(timeout=15000)
    fits(page)
    navigate(page, "instrumentos")
    page.locator('[data-action="instrument"]').first.click()
    expect(page.locator("dialog table")).to_be_visible()
    fits(page)
    page.keyboard.press("Escape")
    page.click('[data-action="audit"]')
    expect(page.locator("dialog table").first).to_be_visible()
    fits(page)
    page.keyboard.press("Escape")


def benchmark(page):
    navigate(page, "campanhas")
    page.click('[data-action="benchmark"]')
    page.select_option("#benchkey", "C")
    page.click("#benchmark button")
    expect(page.locator("a.row").filter(has_text="Concluída")).to_have_count(4, timeout=120000)
    page.click('[data-action="compare"]')
    page.select_option("#cmp2", index=3)
    page.click("#compare button")
    expect(page.locator("#diff tbody tr")).to_have_count(3)
    assert set(page.locator("#diff tbody td:first-child").all_text_contents()) == {
        "Adaptativa",
        "Grade fixa",
        "Aleatória",
    }
    fits(page)
    page.keyboard.press("Escape")


def scheduled(page):
    page.click('.top [data-action="new"]')
    page.select_option("#key", "C")
    page.fill("#limit", "1")
    page.locator("#mission summary").last.click()
    page.fill("#cycles", "3")
    page.fill("#hours", "1")
    expect(page.locator("#seriesInfo")).to_contain_text("Até 3 simulações")
    page.click("#mission button[type=submit]")
    expect(page.locator("a[download]")).to_be_visible(timeout=60000)
    expect(page.locator("main")).to_contain_text("Ciclo 1 de 3")
    page.once("dialog", lambda d: d.accept())
    page.click('[data-action="cancel-series"]')
    expect(page.locator("#alert")).to_contain_text("2 ciclos cancelados")
    navigate(page, "campanhas")
    expect(page.locator("a.row").filter(has_text="Cancelada")).to_have_count(2)


def check(pw, url, folder, cli, mobile, campaign_data=None):
    width = 390 if mobile else 1440
    browser = pw.chromium.launch(
        executable_path=which("chromium"), args=["--disable-webgl"] if mobile else []
    )
    errors = []
    try:
        page = browser.new_page(
            viewport={"width": width, "height": 844}, has_touch=mobile, is_mobile=mobile
        )
        page.set_default_timeout(15000)
        page.on("pageerror", lambda err: errors.append(str(err)))

        def on_response(response):
            if response.status >= 400:
                errors.append((response.url, response.status))

        page.on("response", on_response)
        page.goto(url)
        expect(page.locator("#retina [data-mode]")).to_have_attribute(
            "data-mode", "2d" if mobile else "webgl2"
        )
        fits(page)
        if mobile:
            page.tap('.top [data-action="new"]')
            page.click("#mission summary")
            fits(page)
            page.click('dialog [data-action="close"]')
            uid, data = campaign_data
            navigate(page, "campanhas")
            page.click(f'a.row[href="#campanhas/{uid}"]')
            expect(page.locator("a[download]")).to_be_visible()
            fits(page)
            page.click(f'a[href="#matrix/{uid}"]')
        else:
            uid, data = campaign(page, folder, cli)
        matrix(page, uid, data)
        if not mobile:
            review(page, uid, data, cli)
        else:
            navigate(page, "revisao")
            page.select_option("#choose", uid)
            expect(page.locator("main")).to_contain_text("Comparador de teste")
            expect(page.locator("main")).to_contain_text("Rejeição de teste")
            fits(page)
        navigation(page)
        if not mobile:
            benchmark(page)
            scheduled(page)
        navigate(page, "pesquisador")
        expect(page.locator(".reading .chart")).to_be_visible()
        fits(page)
        assert not errors, errors
        print(
            f"PASS {width}px · Matrix, navegação e campanha"
            + ("" if mobile else ", ZIP, revisão e estratégias")
        )
        return uid, data
    finally:
        browser.close()


if __name__ == "__main__":
    expect.set_options(timeout=15000)
    with TemporaryDirectory() as tmp, server(Path(tmp)) as (url, cli), sync_playwright() as pw:
        first = check(pw, url, Path(tmp), cli, False)
        check(pw, url, Path(tmp), cli, True, first)
