"""C6-AUDIT/1: every check in one run, one table of all compared values, one summary."""

from hashlib import sha256
from pathlib import Path
import json
import subprocess

from . import DATA, RESULTS, ROOT, artifact_audit, custody, records_audit, review, sorted_audit
from .util import AUDIT_COLUMNS, tally, write_csv, write_json

TABLE = RESULTS / "audit_table.csv"
SUMMARY = RESULTS / "C6-AUDIT-1.summary.json"
INVENTORY = DATA / "cycle6.sha256"
PROTECTED = ("manifests/cycle5", "manifests/discovery", "manifests/matrix", "results", "archive", "migration", "data",
             "retina_cycle5", "docs/phase4/NEGATIVE_RESULTS.md", "docs/phase5/NEGATIVE_RESULTS.md",
             "docs/phase5/continuation/NEGATIVE_RESULTS.md", "negative-results")
FROZEN_INVENTORIES = ("manifests/cycle5/cycle5.sha256", "manifests/cycle5/artifact/artifact.sha256",
                      "manifests/cycle5/sorted/sorted.sha256", "manifests/cycle5/within_cone/within_cone.sha256",
                      "manifests/cycle5/measures/measures.sha256")


def run(inputs, matrix=None):
    """All checks that need the pinned inputs. Writes the table and the summary."""
    sorted_rows = sorted_audit.audit(inputs)
    influence = sorted_audit.influence(inputs)
    artifact = artifact_audit.audit(inputs)
    records = records_audit.audit()
    replay = review.replays(inputs, matrix)
    rows = sorted_rows["rows"] + artifact["rows"] + records["rows"]
    write_csv(TABLE, rows, AUDIT_COLUMNS)
    by_target = {}
    for one in rows:
        by_target.setdefault(one["target"], []).append(one)
    levels = {"C5-SORTED/1": "A", "C5-ARTIFACT/1": "A", "D01": "C", "D03-E4": "C", "C5-WITHIN/1": "B",
              "PRJNA707351 P23H": "C (design arithmetic); execution BLOCKED_BY_ACCESS", "Mueller repurposing (PR 22)": "D"}
    summary = dict(id="C6-AUDIT/1", knew_the_results=True, name="internal computational check, not an independent review",
                   rows=len(rows), tally=tally(rows),
                   targets={target: dict(level=levels.get(target, "?"), rows=len(found), tally=tally(found))
                            for target, found in by_target.items()},
                   replay={k: v for k, v in replay.items() if k != "rule"},
                   influence_tokens=influence["summary_tokens"])
    write_json(SUMMARY, summary)
    return summary


def files():
    """What the inventory pins: the plans, the register, the results, the package and its tests."""
    out = []
    for folder, pattern in ((DATA, "**/*"), (ROOT / "retina_cycle6", "*.py"), (ROOT / "retina_cycle6", "*.html"), (ROOT / "tests/cycle6", "*.py")):
        out += [p for p in sorted(folder.glob(pattern)) if p.is_file() and p != INVENTORY and "__pycache__" not in p.parts]
    return out


def write_inventory():
    lines = [f"{sha256(path.read_bytes()).hexdigest()}  {path.relative_to(ROOT).as_posix()}" for path in files()]
    INVENTORY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def check_inventory(path=INVENTORY, complete=True):
    """Every listed file has its digest. With `complete`, no pinned folder holds a file that is not listed."""
    listed, faults = {}, []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            listed[name.strip()] = digest
    for name, digest in listed.items():
        target = ROOT / name
        if not target.is_file():
            faults.append(f"missing: {name}")
        elif sha256(target.read_bytes()).hexdigest() != digest:
            faults.append(f"changed: {name}")
    if complete:
        faults += [f"not listed: {p.relative_to(ROOT).as_posix()}" for p in files() if p.relative_to(ROOT).as_posix() not in listed]
    return faults


def protected_changes(base="origin/main"):
    """Files of the protected folders that differ from the merge base with base. None when git or base ref is unavailable."""
    try:
        merge_base = subprocess.run(
            ["git", "-C", str(ROOT), "merge-base", base, "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        found_raw = subprocess.run(
            ["git", "-C", str(ROOT), "diff", "--name-only", "-z", merge_base, "--", *PROTECTED],
            capture_output=True, text=True, check=True,
        ).stdout
        fresh_raw = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--others", "--exclude-standard", "-z", "--", *PROTECTED],
            capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    found = [p for p in found_raw.split("\0") if p]
    fresh = [p for p in fresh_raw.split("\0") if p]
    return sorted(set(found + fresh))


def verify():
    """Offline. No input is read and nothing is fetched."""
    checks = []
    def check(name, passed, detail=""):
        checks.append(dict(check=name, status="PASS" if passed else "FAIL", detail=detail))
    faults = check_inventory()
    check("inventory of Cycle 6", not faults, "; ".join(faults[:5]))
    for path in FROZEN_INVENTORIES:
        if (ROOT / path).is_file():
            faults = check_inventory(ROOT / path, complete=False)
            check(f"frozen inventory {path}", not faults, "; ".join(faults[:5]))
    stored = custody.REGISTER.read_text(encoding="utf-8")
    check("exposure register is the one the frozen records give", stored == json.dumps(custody.build(), indent=1, sort_keys=True) + "\n")
    reg = custody.register()
    check("no identifier is both reserved and exposed", not reg["ambiguous_tokens"])
    held = json.loads((ROOT / "manifests/cycle5/artifact/plan.json").read_text(encoding="utf-8"))
    refused = True
    for dataset in held["datasets"]:
        if dataset["held"]:
            try:
                custody.pin_of(dataset["table"]["url"], reg)
                refused = False
            except custody.Refused:
                pass
    check("the held series is refused by custody", refused)
    for name in ("C6-SORTED-AUDIT-1.json", "C6-ARTIFACT-AUDIT-1.json", "C6-RECORDS-AUDIT-1.json"):
        found = json.loads((RESULTS / name).read_text(encoding="utf-8"))
        check(f"{name}: no mismatch", found["tally"]["MISMATCH"] == 0 and found["tally"]["INDETERMINATE_BY_ROUNDING"] == 0,
              json.dumps(found["tally"]))
    try:
        check("battery seal addendum", review.check_battery_seal())
    except review.Mismatch as error:
        check("battery seal addendum", False, str(error))
    changed = protected_changes()
    check("protected folders unchanged against merge-base with origin/main", changed == [],
          "git or baseline ref not available" if changed is None else ", ".join(changed[:5]))
    return dict(status="PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL", checks=checks, clinical_n=0)
