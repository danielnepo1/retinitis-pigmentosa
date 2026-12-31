"""Layer a narrow change receipt over the immutable English inventories."""

import hashlib
import re

from . import DATA, ROOT

BASE = {
    "manifests/discovery/cycle4.sha256": "f52ce6661b80b99d25a51dd0c1f10b424de10f26cb78b2f1d22b3de37a2cb2ec",
    "manifests/discovery/cycle3.sha256": "996eec1226daff7de4e88d32f930d42d0fcdcab74b37d8d74726140a09d10531",
    "docs/consultation/edition-1.sha256": "1e08f0d5af72a8974f6e827c5558bd9f49dd9c8fcdbe137f00b340e354ca6a52",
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


def edition_one():
    baseline = cycle_two()
    receipt = ROOT / "docs/consultation/edition-1.sha256"
    return baseline | consultation(receipt.read_text().splitlines())


# Closed overlay. No existing research record, report hash or protocol is replaceable.
C3_REPLACE = {
    "retina_discovery/catalog.py", "retina_discovery/revision.py", "retina_matrix/release.py",
    "retina_matrix/web/discovery.js", "retina_matrix/web/style.css",
    "tests/discovery/test_revision.py", "tests/matrix/browser.py",
}
C3_AUDIT_DOCUMENTS = {
    "docs/discovery/cycle3/audit/RUNS.txt",
    "docs/discovery/cycle3/audit/Summary-for-Daniel.pt-BR.pdf",
}
C3_ADD = C3_AUDIT_DOCUMENTS | {
    # The existing exporter joins the inventory for the first time.
    "scripts/consultation_export.py", "scripts/c3_subsets.py",
    "manifests/discovery/cycle3/subsets_protocol.json", "manifests/discovery/cycle3/subsets.json",
    "docs/discovery/CYCLE3.md", "docs/discovery/VERIFY.md",
    "manifests/discovery/cycle3/cohort_sources.csv", "retina_discovery/cycle3.py",
    "tests/discovery/test_cycle3.py",
    *(f"manifests/discovery/history/{i:06d}.json" for i in (8, 9, 10)),
    *(f"docs/discovery/cycle3/{key}.md" for key in (
        "AMBIENT", "COHORTS", "D02", "D02_PROTOCOL", "DISCORDANCE", "REGIONAL",
        "REGIONAL_PROTOCOL", "SINGLECELL", "HYPOTHESES", "HANDOFF")),
    *(f"manifests/discovery/cycle3/{key}.json" for key in (
        "ambient", "bench", "cohorts", "d04_question", "discordance", "discordance_protocol",
        "hypotheses", "papers", "regional", "singlecell", "singlecell_protocol", "provenance")),
    *(f"retina_discovery/c3_{key}.py" for key in (
        "bench", "discordance", "regional", "scout", "singlecell")),
    *(f"scripts/c3_{key}.py" for key in ("sources", "regional_review", "bench_review", "discordance_review")),
    *(f"tests/discovery/test_c3_{key}.py" for key in ("bench", "discordance", "scout", "singlecell")),
}


def cycle_three(previous, lines):
    if not C3_REPLACE.issubset(previous) or C3_ADD.intersection(previous):
        raise ValueError("Unexpected pre-cycle three inventory")
    entries = {}
    for line in lines:
        checksum, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or name in entries
                or name not in C3_REPLACE | C3_ADD):
            raise ValueError(f"Invalid cycle three entry for {name}")
        entries[name] = checksum
    if entries.keys() != C3_REPLACE | C3_ADD:
        raise ValueError("Incomplete cycle three receipt")
    return previous | entries


def cycle_three_edition():
    return cycle_three(edition_one(), (DATA / "cycle3.sha256").read_text().splitlines())


C4_REPLACE = {
    "retina_discovery/catalog.py", "retina_discovery/revision.py",
    "retina_matrix/release.py", "tests/discovery/test_cycle3.py",
}
C4_AUDIT_DOCUMENTS = {"docs/discovery/cycle4/Summary-for-Daniel.pt-BR.pdf"}
C4_ADD = C4_AUDIT_DOCUMENTS | {
    "docs/discovery/CYCLE4_PREREG.md", "docs/discovery/VERIFY_CYCLE4.md",
    "manifests/discovery/cycle4/g4_protocol.json", "manifests/discovery/cycle4/g6_protocol.json",
    "manifests/discovery/cycle4/prereg_bench.json",
    "retina_discovery/c4_common.py", "retina_discovery/c4_inputs.py",
    "retina_discovery/c4_g4_ambient.py", "retina_discovery/c4_g6_external.py",
    "retina_discovery/c4_prereg_bench.py",
    "tests/cycle4/test_g4.py", "tests/cycle4/test_g6.py", "tests/cycle4/test_prereg.py",
}


def cycle_four(previous, lines):
    if not C4_REPLACE.issubset(previous) or C4_ADD.intersection(previous):
        raise ValueError("Unexpected pre-cycle four inventory")
    entries = {}
    for line in lines:
        checksum, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or name in entries
                or name not in C4_REPLACE | C4_ADD):
            raise ValueError(f"Invalid cycle four entry for {name}")
        entries[name] = checksum
    if entries.keys() != C4_REPLACE | C4_ADD:
        raise ValueError("Incomplete cycle four receipt")
    return previous | entries


def cycle_four_edition():
    return cycle_four(cycle_three_edition(), (DATA / "cycle4.sha256").read_text().splitlines())


# Observatory is a reader of the sealed cycles. It can replace only integration
# files and this verifier. It cannot supersede a protocol or a research result.
OBS_REPLACE = {
    "README.md", ".claude/tools/claims.json", "retina_discovery/revision.py",
    "tests/cycle4/test_prereg.py", "retina_matrix/server.py",
    "retina_matrix/web/app.js", "retina_matrix/web/style.css",
}
OBS_ADD = {
    "tests/consultation/browser.py",  # Existing regression, first covered by this edition.
    "retina_discovery/observatory_design.py",
    "retina_discovery/observatory.py", "retina_discovery/observatory_analysis.py",
    "retina_matrix/web/observatory.js", "retina_matrix/web/observatory.css",
    "scripts/observatory_review.py", "scripts/observatory_export.py",
    *(f"tests/observatory/{name}.py" for name in ("test_analysis", "test_atlas", "browser")),
    *(f"manifests/discovery/observatory/{name}.json"
      for name in ("import", "sources", "hypotheses", "evidence")),
    *(f"docs/discovery/observatory/{name}.md"
      for name in ("README", "ANALYSIS", "CAUSAL", "REVIEW", "HANDOFF")),
}


def observatory(previous, lines):
    if not OBS_REPLACE.issubset(previous) or OBS_ADD.intersection(previous):
        raise ValueError("Unexpected pre-Observatory inventory")
    entries = {}
    for line in lines:
        checksum, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or name in entries
                or name not in OBS_REPLACE | OBS_ADD):
            raise ValueError(f"Invalid Observatory entry for {name}")
        entries[name] = checksum
    if entries.keys() != OBS_REPLACE | OBS_ADD:
        raise ValueError("Incomplete Observatory receipt")
    return previous | entries


def observatory_edition():
    return observatory(cycle_four_edition(), (DATA / "observatory.sha256").read_text().splitlines())


# Issue 19 repairs the Phase 2 link checker. Only that script, this overlay
# loader and the Observatory receipt test may change. No document, protocol,
# result or earlier receipt is replaceable through this layer.
I19_REPLACE = {
    "scripts/verify_phase2.py", "retina_discovery/revision.py",
    "tests/observatory/test_atlas.py",
}


def issue19(previous, lines):
    # scripts/verify_phase2.py is pinned by the English edition inventory, which
    # the English audit checks before applying these overlays.
    if not I19_REPLACE - {"scripts/verify_phase2.py"} <= previous.keys():
        raise ValueError("Unexpected pre-issue-19 inventory")
    entries = {}
    for line in lines:
        checksum, name = line.split("  ", 1)
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or name in entries
                or name not in I19_REPLACE):
            raise ValueError(f"Invalid issue 19 entry for {name}")
        entries[name] = checksum
    if entries.keys() != I19_REPLACE:
        raise ValueError("Incomplete issue 19 receipt")
    return previous | entries


def updates():
    return issue19(observatory_edition(), (DATA / "issue19.sha256").read_text().splitlines())
