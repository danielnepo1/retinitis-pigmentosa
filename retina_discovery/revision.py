"""Layer a narrow change receipt over the immutable English inventories."""

import hashlib
import re

from . import DATA, ROOT

BASE = {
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


def updates():
    for name, expected in BASE.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Changed historical inventory {name}")
    return parse_updates((DATA / "release.sha256").read_text().splitlines())
