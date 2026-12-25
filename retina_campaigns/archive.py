"""Export without individual data. The conference does not execute ZIP files."""

from io import BytesIO
import json
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from retina_lab.core.identity import encode
from retina_lab.core.scheduler import run
from .design import fingerprint, next_design, protocol, observed, settings
from .research import finish
from .store import identity
from .worker import stop_reason


def package(store, uid):
    d = store.get(uid)
    if d["state"] != "done":
        raise ValueError("The campaign must be completed.")
    buf = BytesIO()
    with ZipFile(buf, "w", ZIP_DEFLATED) as z:
        z.writestr(
            "campaign.json",
            encode(
                {
                    k: d[k]
                    for k in ("plan", "identity", "seal", "approved", "trials", "report", "checksum")
                }
            ),
        )
        z.writestr(
            "audit.json",
            encode(
                dict(
                    id=d["id"], events=d["events"], reviews=d["reviews"], cpu=d["cpu"], bytes=d["bytes"]
                )
            ),
        )
        z.writestr(
            "README.txt",
            "Use the corresponding Retina Lab 2 version at the root of the repository.\n"
            "python -m retina_campaigns verify pacote.zip\n"
            "The history includes aggregated measurements of synthetic scenarios and retrospective re-analyses.\n"
            "The operational audit is separate from the scientific hash.\n",
        )
        from retina_english import english
        z.writestr("report.en.json", encode(english(d["report"], schema=True)))
    return buf.getvalue()


def verify(source):
    with ZipFile(source) as z:
        if z.namelist().count("campaign.json") != 1:
            raise ValueError("Absent or duplicate scientific record.")
        if z.getinfo("campaign.json").file_size > 12 * 1024**2:
            raise ValueError("File goes over the limit.")
        d = json.loads(z.read("campaign.json"))
    p = settings(d["plan"])
    if encode(d["plan"]) != encode(p):
        raise ValueError("Plan's incomplete.")
    if d["identity"] != identity(p) or len(d["trials"]) > p["limit"]:
        raise ValueError("Different edition, data or budget.")
    if len(d["approved"]) > 100:
        raise ValueError("Overachieving candidates.")
    chain = fingerprint([p, d["identity"], d["approved"]])
    if chain != d["seal"]:
        raise ValueError("Diverging plan.")
    history = []
    with tempfile.TemporaryDirectory() as tmp:
        for expected in d["trials"]:
            if stop_reason(dict(count=len(history), plan=p, trials=history)):
                raise ValueError("Assay over.")
            design = next_design(p, history)
            if not design or design != expected["design"]:
                raise ValueError("Disparaging decision.")
            actual = observed(run(protocol(p, design), tmp), design)
            if encode(actual) != encode(expected):
                raise ValueError("Diversifying observation.")
            history.append(actual)
            chain = fingerprint([chain, actual])
    if not stop_reason(dict(count=len(history), plan=p, trials=history)) and next_design(p, history):
        raise ValueError("Campaign incomplete.")
    summary = finish(p, history, d["approved"])
    if fingerprint([chain, summary]) != d["checksum"] or encode(summary) != encode(d["report"]):
        raise ValueError("Disparaging report.")
    return dict(status="PASS", trials=len(history), checksum=d["checksum"])
