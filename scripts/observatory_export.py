"""Export the same public, read-only Matrix atlas for a disconnected browser."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from retina_discovery.observatory import atlas, checked_bytes, inventory


def build():
    packet = atlas()
    pins = inventory()
    css = checked_bytes("retina_matrix/web/observatory.css", pins).decode()
    js = checked_bytes("retina_matrix/web/observatory.js", pins).decode()
    # Never put publication metadata in executable JavaScript.
    payload = json.dumps(packet, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Retina Observatory · Offline research edition</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f3f7f9;font:15px/1.5 system-ui,sans-serif;--ink:#122e3c;color:var(--ink)}}
main,header{{max-width:1340px;width:92%;margin:auto}}
header{{padding:16px 0;font-size:13px;color:#526b79;border-bottom:1px solid #cbdde3;margin-bottom:18px}}
button{{padding:0;border:0;background:none;font:inherit}}
a{{text-decoration:none}}
{css}
</style></head><body>
<header>Retina Lab &nbsp; / &nbsp; Matrix · Offline research edition · No clinical use</header>
<main><noscript>Enable JavaScript to read the offline atlas.</noscript></main>
<footer style="max-width:1340px;width:92%;margin:1rem auto 2rem;font-size:13px">
Required Notice: Copyright 2026 Daniel Monteiro Bittencourt Nepomuceno
(https://github.com/danielnepo1/retinose-pigmentar) ·
<a href="https://polyformproject.org/licenses/noncommercial/1.0.0/" rel="noreferrer">PolyForm Noncommercial 1.0.0</a> ·
Original documentation <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="noreferrer">CC BY-NC-SA 4.0</a>.
External studies and data retain their own rights.</footer>
<script type="application/json" id="records">{payload}</script>
<script type="module">
{js}
renderObservatory(document.querySelector("main"),JSON.parse(document.querySelector("#records").textContent));
</script></body></html>
""".encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("Choose an output outside the source tree")
    raw = build()
    with args.output.open("xb") as handle:
        handle.write(raw)
