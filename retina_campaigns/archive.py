"""Exportar sem dados individuais. A conferência não executa arquivos vindos do ZIP."""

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
        raise ValueError("É necessário concluir a campanha.")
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
            "LEIA-ME.txt",
            "Use a versão correspondente do Retina Lab 2 na raiz do repositório.\n"
            "python -m retina_campaigns verify pacote.zip\n"
            "O histórico inclui medições agregadas de cenários sintéticos e reanálises retrospectivas.\n"
            "A auditoria operacional é separada do hash científico.\n",
        )
    return buf.getvalue()


def verify(source):
    with ZipFile(source) as z:
        if z.namelist().count("campaign.json") != 1:
            raise ValueError("Registro científico ausente ou duplicado.")
        if z.getinfo("campaign.json").file_size > 12 * 1024**2:
            raise ValueError("Arquivo excede o limite.")
        d = json.loads(z.read("campaign.json"))
    p = settings(d["plan"])
    if encode(d["plan"]) != encode(p):
        raise ValueError("Plano incompleto.")
    if d["identity"] != identity(p) or len(d["trials"]) > p["limit"]:
        raise ValueError("Edição, dados ou orçamento divergentes.")
    if len(d["approved"]) > 100:
        raise ValueError("Excesso de candidatos.")
    chain = fingerprint([p, d["identity"], d["approved"]])
    if chain != d["seal"]:
        raise ValueError("Plano divergente.")
    history = []
    with tempfile.TemporaryDirectory() as tmp:
        for expected in d["trials"]:
            if stop_reason(dict(count=len(history), plan=p, trials=history)):
                raise ValueError("Ensaio excedente.")
            design = next_design(p, history)
            if not design or design != expected["design"]:
                raise ValueError("Decisão divergente.")
            actual = observed(run(protocol(p, design), tmp), design)
            if encode(actual) != encode(expected):
                raise ValueError("Observação divergente.")
            history.append(actual)
            chain = fingerprint([chain, actual])
    if not stop_reason(dict(count=len(history), plan=p, trials=history)) and next_design(p, history):
        raise ValueError("Campanha incompleta.")
    summary = finish(p, history, d["approved"])
    if fingerprint([chain, summary]) != d["checksum"] or encode(summary) != encode(d["report"]):
        raise ValueError("Relatório divergente.")
    return dict(status="PASS", trials=len(history), checksum=d["checksum"])
