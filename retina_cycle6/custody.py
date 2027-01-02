"""Custody. What this cycle may fetch or open, decided before any byte is read.

Two rules, both applied on every route, a cache included:

1. A reserved, held, sealed or private identifier, or any alias of one, is refused wherever it appears:
   in a URL, in a query, in a path or in a file name. The refusal happens before the file is opened.
2. A table of results is read only when the register lists it as already exposed by an earlier,
   recorded analysis of this repository, with its URL, size and sha256. An identifier that the
   register does not know is refused for that purpose: an ambiguous identity is not available.

The register is built from the frozen plans of the earlier cycles and from a short list written here.
It adds nothing to those plans and changes none of them.
"""

from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess

from . import DATA, ROOT

REGISTER = DATA / "exposure_register.json"
ACCESSION = re.compile(r"(?<![A-Za-z0-9])(?:(?:GSE|GSM|GPL|PRJNA|PRJEB|SRP|SRX|SRR|SRS|SAMN|ERP)\d+|E-MTAB-\d+)(?!\d|nnn)",
                       re.IGNORECASE)
RESERVED_CLASSES = ("HELD_FOR_OWNER", "RESERVED_PENDING_OWNER_DECISION", "PRIVATE", "SEALED", "CUSTODIAN_RESERVE",
                    "LEFT_UNOPENED_FOR_M1_SELECTION", "LEAD_NOT_SCREENED")
EXPOSED_CLASSES = ("EXPOSED_RESULTS", "EXPOSED_MATRIX")

# Written by hand from the records named beside each entry. Aliases are added from the frozen registers.
STATIC = [
    dict(id="GSE281959", cls="HELD_FOR_OWNER", known_aliases=["PRJNA1186154"],
         why="Registered in C5-ARTIFACT/1 with pinned table and contrasts. Its header and gene identifiers were read, "
             "no value was. Held for the owner's decision because Cycle 3 kept its outcomes closed.",
         sources=["manifests/cycle5/artifact/plan.json (datasets, held: true)", "manifests/discovery/cycle3/cohorts.json"]),
    dict(id="PRJNA1565336", cls="RESERVED_PENDING_OWNER_DECISION", known_aliases=["GSE355465", "SRP758127"],
         why="The one project that the Cycle 5 screen by metadata held for the owner. It may serve G6, so it is not opened.",
         sources=["manifests/cycle5/COHORT_ELIGIBILITY.csv", "manifests/cycle5/reserve_protection.json",
                  "manifests/cycle5/sra_design_scan.json"]),
    dict(id="PRJNA707351", cls="PRIVATE", known_aliases=[],
         why="Raw and processed files are private, shared by the original authors. Earlier cycles recorded a structural "
             "inventory and the Mueller report; the P23H protocol of pull request 17 has no execution receipt here. "
             "Nothing of this project is fetched or opened in Cycle 6.",
         sources=["docs/muller_repurposing/PROTOCOL-v1.0.md", "docs/cycle5/README.md (gate RC5-1)"]),
    *[dict(id=project, cls="LEFT_UNOPENED_FOR_M1_SELECTION", known_aliases=[],
           why="Left unopened for the registered selection of protocol M1 (pull request 21).",
           sources=["manifests/cycle5/COHORT_ELIGIBILITY.csv"])
      for project in ("PRJNA1192307", "PRJNA294311", "PRJNA605144", "PRJNA605145", "PRJNA639510")],
    *[dict(id=lead, cls="LEAD_NOT_SCREENED", known_aliases=[],
           why="A lead read in search summaries only. Its repository record was not opened and it is not screened.",
           sources=["manifests/cycle5/leads.json", "manifests/cycle5/COHORT_ELIGIBILITY.csv"])
      for lead in ("E-MTAB-16122", "E-MTAB-12183")],
    dict(id="CONE-M1/1 sealed material", cls="SEALED", known_aliases=[],
         why="The registered search, the selection and the sealed seed of protocol M1 (pull request 21) are not run.",
         sources=["manifests/cycle5/m1_register.json", "manifests/cycle5/reserve_protection.json"]),
    dict(id="C5-STRESS/1 sealed seed", cls="SEALED", known_aliases=[],
         why="Only the development seeds of the stress battery are released. The sealed seed is not run.",
         sources=["docs/cycle5/STRESS_DEVELOPMENT.md"]),
    dict(id="C4-G6-v1 reserve cohort", cls="CUSTODIAN_RESERVE", known_aliases=[],
         why="The first eligible entry of the custodian's register, which is sealed outside the repository. No cohort "
             "is named, so any untreated rd10 against wild type single-cell cohort at P21 that this repository has not "
             "yet opened is treated as reserved.",
         sources=["manifests/discovery/cycle4/g6_protocol.json", "manifests/cycle5/reserve_protection.json"]),
]


class Refused(Exception):
    """An access that custody does not allow. Raised before anything is read."""


def accessions(text):
    return sorted({match.group(0).upper() for match in ACCESSION.finditer(text)})


def _pins(node, found):
    """Every object of a frozen record that names a file by URL, size and sha256."""
    if isinstance(node, dict):
        if isinstance(node.get("url"), str) and isinstance(node.get("sha256"), str):
            found.append(dict(url=node["url"], sha256=node["sha256"], bytes=node.get("bytes"),
                              name=node.get("name") or node.get("file") or node["url"].rsplit("/", 1)[-1]))
        for value in node.values():
            _pins(value, found)
    elif isinstance(node, list):
        for value in node:
            _pins(value, found)
    return found


def _sorted_url(sample):
    gsm = sample["gsm"]
    return f"https://ftp.ncbi.nlm.nih.gov/geo/samples/{gsm[:-3]}nnn/{gsm}/suppl/{sample['file']}"


def build(root=ROOT):
    """The register, from the frozen records. Deterministic: same records, same bytes."""
    root = Path(root)

    def load(path):
        return json.loads((root / path).read_text(encoding="utf-8"))

    aliases = load("manifests/cycle5/geo_aliases.json")
    artifact, sorted_plan = load("manifests/cycle5/artifact/plan.json"), load("manifests/cycle5/sorted/plan.json")
    entries = [dict({k: v for k, v in one.items() if k != "known_aliases"}, aliases=sorted(one["known_aliases"]),
                    pins=[]) for one in STATIC]
    by_id = {one["id"]: one for one in entries}

    def alias_of(series):
        return [a for a in accessions(json.dumps({k: v for k, v in aliases.get(series, {}).items() if k != "design"}))
                if a != series]

    for dataset in artifact["datasets"]:
        named = accessions(json.dumps(dataset.get("identifiers", {})) + " " + dataset["id"])
        if dataset["held"]:
            held = by_id[dataset["id"]]
            held["aliases"] = sorted((set(held["aliases"]) | set(named) | set(alias_of(dataset["id"]))) - {dataset["id"]})
            held["pins_never_fetched"] = [dataset["table"]["url"]]
            continue
        entries.append(dict(id=dataset["id"], cls="EXPOSED_RESULTS", by="C5-ARTIFACT/1",
                            why="Processed whole-retina table read by the recorded run of C5-ARTIFACT/1.",
                            aliases=sorted((set(named) | set(alias_of(dataset["id"]))) - {dataset["id"]}),
                            pins=[dict(url=dataset["table"]["url"], name=dataset["table"]["name"],
                                       bytes=dataset["table"]["bytes"], sha256=dataset["table"]["sha256"])],
                            sources=["manifests/cycle5/artifact/plan.json", "manifests/cycle5/artifact/result.json"]))
    for series in sorted_plan["source"]["series"]:
        samples = [s for s in sorted_plan["samples"] if s["series"] == series["id"]]
        entries.append(dict(id=series["id"], cls="EXPOSED_RESULTS", by="C5-SORTED/1",
                            why=f"{len(samples)} per-sample count files of control samples read by the recorded run of "
                                "C5-SORTED/1. The other samples of the series (treated eyes) were not read and stay unread.",
                            aliases=sorted({series["bioproject"], series["sra"]} | {s["gsm"] for s in samples}),
                            pins=[dict(url=_sorted_url(s), name=s["file"], bytes=s["bytes"], sha256=s["sha256"])
                                  for s in samples],
                            sources=["manifests/cycle5/sorted/plan.json", "manifests/cycle5/sorted/result.json"]))
    d03 = load("manifests/discovery/d03_sources.json")
    entries.append(dict(id="GSE183206", cls="EXPOSED_MATRIX", by="D03, C5-WITHIN/1, C5-ARTIFACT/1 (reference)",
                        why="Aggregated filtered single-cell matrix of four mice, opened by D03 and read again by the "
                            "recorded runs of Cycle 5. A published re-analysis of the same mice adds no animal.",
                        aliases=sorted(set(accessions(json.dumps(d03))) - {"GSE183206"}), pins=_pins(d03, []),
                        sources=["manifests/discovery/d03_sources.json"]))
    for series, alias, by, what in (
            ("GSE169527", ["PRJNA716982", "SRP311963"], "D01", "The training input of D01. Not read again in Cycle 6."),
            ("GSE334684", ["PRJNA1476176"], "D01", "The test target of D01. Not read again in Cycle 6."),
            ("GSE203481", ["PRJNA840925"], "Cycle 3", "A preliminary contrast was supplied in Cycle 3. Not read again.")):
        entries.append(dict(id=series, cls="EXPOSED_EARLIER_NOT_PINNED", by=by, why=what, aliases=alias, pins=[],
                            sources=["manifests/discovery/prediction.json", "manifests/discovery/cycle3/cohorts.json"]))
    reserved = sorted({token for one in entries if one["cls"] in RESERVED_CLASSES
                       for token in accessions(one["id"] + " " + " ".join(one["aliases"]))})
    exposed = sorted({token for one in entries if one["cls"] in EXPOSED_CLASSES
                      for token in accessions(one["id"] + " " + " ".join(one["aliases"]))})
    clash = sorted(set(reserved) & set(exposed))
    return dict(id="C6-EXPOSURE/1", written_before="any fetch or read of Cycle 6",
                rule="Reserved tokens are refused on every route. A table of results is read only from a pin listed here.",
                reserved_tokens=reserved, exposed_tokens=exposed,
                ambiguous_tokens=clash, entries=sorted(entries, key=lambda one: (one["cls"], one["id"])))


def write(root=ROOT):
    text = json.dumps(build(root), indent=1, sort_keys=True) + "\n"
    REGISTER.parent.mkdir(parents=True, exist_ok=True)
    REGISTER.write_text(text, encoding="utf-8")
    return text


def register():
    return json.loads(REGISTER.read_text(encoding="utf-8"))


def check(*texts, reg=None):
    """Refuse when any text names a reserved identifier or an alias of one. Returns the texts unchanged."""
    reg = reg or register()
    denied = set(reg["reserved_tokens"]) | set(reg["ambiguous_tokens"])
    for text in texts:
        hit = sorted(denied & set(accessions(str(text))))
        if hit:
            raise Refused(f"reserved identifier {', '.join(hit)}: not fetched, not opened, not read from a cache")
    return texts


def pin_of(url, reg=None):
    """The pin of an exposed table, or a refusal. An unlisted URL is an unknown identity."""
    reg = reg or register()
    check(url, reg=reg)
    for one in reg["entries"]:
        if one["cls"] in EXPOSED_CLASSES:
            for pin in one["pins"]:
                if pin["url"] == url:
                    return pin
    raise Refused(f"{url} is not a table that the register lists as already exposed")


def authentic(raw, pin):
    if (pin.get("bytes") is not None and len(raw) != pin["bytes"]) or sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError(f"{pin['name']}: the bytes do not match the pin")
    return raw


def outside(folder):
    folder = Path(folder).resolve()
    if folder == ROOT or ROOT in folder.parents:
        raise Refused("external inputs are kept outside the repository")
    return folder


def open_pinned(path, url, reg=None):
    """The bytes of a cached copy of an exposed table, checked against its pin. Custody applies to the path too."""
    reg = reg or register()
    check(str(path), reg=reg)
    pin = pin_of(url, reg)
    return authentic(Path(path).read_bytes(), pin)


def fetch(url, folder, reg=None, offline=False):
    """Fetch one exposed table into a folder outside the repository, or reuse a copy that matches its pin."""
    reg = reg or register()
    pin, folder = pin_of(url, reg), outside(folder)
    target = folder / pin["name"]
    check(str(target), reg=reg)
    if target.exists():
        try:
            authentic(target.read_bytes(), pin)
            return target
        except ValueError:
            target.unlink()
    if offline:
        raise FileNotFoundError(f"{pin['name']} is not in {folder} and the run is offline")
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-sS", "--fail", "--retry", "3", "--max-time", "900", "-o", str(target), url], check=True)
    try:
        authentic(target.read_bytes(), pin)
    except ValueError:
        target.unlink()
        raise
    return target
