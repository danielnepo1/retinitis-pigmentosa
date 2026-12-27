"""Layer a narrow change receipt over the immutable English inventories."""

import hashlib
import re

from . import DATA, ROOT

BASE = {
    "manifests/discovery/cycle2.sha256": "6dd3a1ec6944efe04325d0efafd232b473f5d3995e8f7e253488383f88f30fa9",
    "manifests/discovery/release.sha256": "322c017ebef6b1d8480e62c55b1a6b89eed2a367b0dcac54b430405f87028a42",
    "manifests/lab/release.json": "a80c965f28ce941055387e2c2d5c6357dfe935890c4a3bbeea50831b14f9f0c2",
    "migration/edition.sha256": "0cd49d870422151efb1213a73d1844faabbb5e8128ac63b50cda1965f03ecbc8",
    "manifests/matrix/release.json": "c6a311aadadd21909e2a3bdd685ce728738d203bf3377b31a49d7367f44e2713",
}
# Only these existing files may have a different checksum in this edition.
CHANGED = {
    ".claude/tools/claims.json", "README.md", "docs/campaigns/CANDIDATES.md",
    "docs/campaigns/README.md", "docs/matrix/VALIDATION.md", "docs/lab/README.md",
    "retina_campaigns/candidates.py", "retina_campaigns/research.py",
    "retina_lab/verify.py", "retina_english/audit.py", "retina_matrix/release.py", "retina_matrix/server.py",
    "retina_matrix/validation.py", "retina_matrix/web/app.js", "retina_matrix/web/style.css",
    "tests/campaigns/test_candidates.py", "tests/campaigns/test_runner.py",
    "tests/matrix/browser.py", "tests/matrix/test_validation.py",
}
NEW = re.compile(
    r"(?:(?:tests/discovery|retina_discovery)/\w+\.py|docs/discovery/\w+\.md|"
    r"manifests/discovery/(?:\w+\.(?:csv|json)|history/\d{6}\.json|base/(?:audit|verify)\.py\.txt)|"
    r"scripts/discovery_review\.py|retina_matrix/web/discovery\.js)"
)


def parse_updates(lines):
    updates = {}
    for line in lines:
        digest, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", digest) or name in updates
                or (name not in CHANGED and not NEW.fullmatch(name))):
            raise ValueError(f"Invalid Discovery receipt entry for {name}")
        updates[name] = digest
    if not CHANGED.issubset(updates):
        raise ValueError("Incomplete Discovery receipt")
    return updates


# Cycle two can only supersede these code, test and prose entries in the first receipt.
# Enumerate every addition too, so that an earlier scientific record cannot be relabeled.
REPLACE = {
    ".claude/tools/claims.json", "README.md", "docs/discovery/README.md",
    "retina_discovery/__main__.py", "retina_discovery/catalog.py", "retina_discovery/history.py",
    "retina_discovery/revision.py", "retina_matrix/web/discovery.js", "retina_matrix/web/style.css",
    "tests/discovery/test_history.py", "tests/discovery/test_revision.py", "tests/matrix/browser.py",
}
ADDITIONS = {
    "docs/discovery/COMPOSITION.md", "docs/discovery/CYCLE2.md", "docs/discovery/D03_PROTOCOL.md",
    "docs/discovery/HETEROGENEITY.md", "docs/discovery/SELECTIVITY.md",
    "manifests/discovery/d03_question.json", "manifests/discovery/d03_result.json",
    "manifests/discovery/d03_sources.json", "manifests/discovery/eligibility.json",
    "manifests/discovery/heterogeneity.json", "manifests/discovery/selectivity.json",
    "manifests/discovery/history/000005.json", "manifests/discovery/history/000006.json",
    "manifests/discovery/history/000007.json",
    "retina_discovery/composition.py", "retina_discovery/heterogeneity.py",
    "retina_discovery/selectivity.py", "retina_discovery/single_cell.py", "scripts/d03_review.py",
    "tests/discovery/test_composition.py", "tests/discovery/test_heterogeneity.py",
    "tests/discovery/test_single_cell.py",
}


def extend(previous, lines):
    if not REPLACE.issubset(previous) or ADDITIONS.intersection(previous):
        raise ValueError("Unexpected first Discovery inventory")
    current = {}
    for line in lines:
        checksum, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or name in current
                or name not in REPLACE | ADDITIONS):
            raise ValueError(f"Invalid cycle two entry for {name}")
        current[name] = checksum
    if current.keys() != REPLACE | ADDITIONS:
        raise ValueError("Incomplete cycle two receipt")
    return previous | current


def cycle_two():
    for name, expected in BASE.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Changed historical inventory {name}")
    first = parse_updates((DATA / "release.sha256").read_text().splitlines())
    return extend(first, (DATA / "cycle2.sha256").read_text().splitlines())

# A separate, closed list for education. It cannot override a scientific record.
GUIDE_ASSETS = frozenset({
    "learn.js", "learn.css", "learn-start.js", "learn-content.js", "learn-mark.svg",
    "learn-guides.webp", "learn-eye.webp", "learn-serif.woff2", "learn-qr.js",
    "learn-qr-LICENSE.txt", "learn-serif-LICENSE.txt", "learn-home.mp3",
    "learn-vision.mp3", "learn-genetics.mp3", "learn-treatment.mp3",
})
CONSULTATION = {"retina_matrix/web/" + asset for asset in GUIDE_ASSETS} | {
    "README.md", "retina_matrix/web/index.html", "retina_matrix/server.py",
    "tests/matrix/browser.py", "retina_discovery/revision.py", "tests/discovery/test_revision.py",
    "scripts/consultation_pilot.py", "tests/consultation/test_pilot.py",
    "docs/consultation/Facilitator.html", "docs/consultation/PILOT.md",
}


def consultation(lines):
    inventory = {}
    for line in lines:
        checksum, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or name in inventory
                or name not in CONSULTATION):
            raise ValueError(f"Invalid consultation entry for {name}")
        inventory[name] = checksum
    if inventory.keys() != CONSULTATION:
        raise ValueError("Incomplete consultation receipt")
    return inventory


def updates():
    baseline = cycle_two()
    receipt = ROOT / "docs/consultation/edition-1.sha256"
    return baseline | consultation(receipt.read_text().splitlines())
