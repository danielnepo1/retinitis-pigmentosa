"""Build one English educational HTML file without a server or a network request.

Use plain text and the allowlisted local assets. No participant state, worker,
private host, API response, survey answers or credentials are exported.
"""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
from retina_discovery.revision import CONSULTATION, updates

WEB = ROOT / "retina_matrix/web"
LAB = ROOT / "retina_lab/dashboard"
PAGES = ("home", "vision", "genetics", "treatment")


def embedded(path, mime):
    return "data:" + mime + ";base64," + b64encode(path.read_bytes()).decode("ascii")


def build():
    # Refuse drift before packaging. The separate verifier also checks the inventory.
    # Keep the guide allowlist. Validate the pinned historical editions and only
    # accept explicit replacements of shared integration code in later receipts.
    inventory = updates()
    for name in sorted(CONSULTATION):
        digest = inventory[name]
        source = ROOT / name
        if (not source.resolve().is_relative_to(ROOT)
                or sha256(source.read_bytes()).hexdigest() != digest):
            raise ValueError(f"Edition mismatch for {name}")
    styles = (WEB / "learn.css").read_text()
    code = (WEB / "learn.js").read_text()
    content = (WEB / "learn-content.js").read_text()
    speech = {key: embedded(WEB / f"learn-{key}.mp3", "audio/mpeg") for key in PAGES}
    icon = embedded(WEB / "learn-mark.svg", "image/svg+xml")
    styles = styles.replace("/inter.woff2", embedded(LAB / "inter.woff2", "font/woff2"))
    styles = styles.replace("/matrix/learn-serif.woff2", embedded(WEB / "learn-serif.woff2", "font/woff2"))
    styles = styles.replace("/matrix/learn-guides.webp", embedded(WEB / "learn-guides.webp", "image/webp"))
    code = code.replace("/matrix/learn-mark.svg", icon)
    code = code.replace("/matrix/learn-eye.webp", embedded(WEB / "learn-eye.webp", "image/webp"))
    if "</script" in (code + content).lower() or "</style" in styles.lower():
        raise ValueError("Unsafe closing tag in bundled text")
    terms = [ROOT / "NOTICE", ROOT / "LICENSE", ROOT / "LICENSE-DOCS",
             LAB / "inter-LICENSE.txt", WEB / "learn-serif-LICENSE.txt",
             ROOT / "docs/consultation/NARRATION.txt"]
    licenses = "\n".join(escape(p.read_text()) for p in terms)
    return f"""<!doctype html>
<html lang="en-US" data-portable>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; media-src data:; font-src data:; base-uri 'none'; form-action 'none'">
<title>Retina Lab · English consultation guides</title>
<link rel="icon" href="{icon}">
<style>{styles}</style>
<template id="credits"><pre>{licenses}</pre></template>
</head>
<body>
<noscript>Enable JavaScript to explore the educational guides. The kit also includes printable summaries.</noscript>
<script>
{content}
retinaGuides.audio = {json.dumps(speech)};
{code}
</script>
</body></html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".html" or args.output.exists():
        parser.error("Choose a new .html path.")
    args.output.write_text(build(), encoding="utf-8")
