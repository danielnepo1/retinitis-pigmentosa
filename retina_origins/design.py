"""Drawing F1. Do not adjust equations to observations F2."""

from collections import defaultdict
import json
from statistics import fmean
from tempfile import TemporaryDirectory

import numpy as np

from retina_matrix import scientist
from retina_matrix.validation import check

from . import DATA


def trajectory(spec, genotype, direct, coupled, clamp=False):
    """Dano direto ou via perda de suporte. Estados adimensionais de 0 a 1."""
    drive, reserve = spec["drive"][genotype], spec["reserve"]
    a, b = spec["structural_loss"], spec["cell_loss"]
    check(spec["step"] == "1 τ" and spec["unit"] == "u.a." and len(drive) == len(reserve)
          and all(type(x) in (int, float) and 0 <= x <= 1
                  for x in [*drive, *reserve, direct, coupled, a, b])
          and direct + coupled <= 1, "Invalid F1 domain")
    structure = cells = 1.
    records = []
    for t, (load, recovery) in enumerate(zip(drive, reserve)):
        support_loss = 0 if clamp and t in spec["clamp"] else load
        # The two columns are also the sensitivities of dysfunction to gains.
        sensitivity = [(1-recovery)*x for x in (load, support_loss)]
        failure = direct*sensitivity[0] + coupled*sensitivity[1]
        state = ("degenerativo" if cells < 1 else "disfuncional" if failure > 0
                 else "compensado" if load > 0 else "healthy")
        records.append(dict(t=t, state=state, rod_drive=load, support=1-support_loss,
                            function=1-failure, structure=structure, cells=cells,
                            sensitivity=sensitivity))
        cells *= 1 - b*(1-structure)
        structure *= 1 - a*failure
    return records


def identify(spec, clamp):
    k = spec["strength"]
    direct, coupled = {}, {}
    for g in spec["drive"]:
        direct[g] = trajectory(spec, g, k, 0, clamp)
        coupled[g] = trajectory(spec, g, 0, k, clamp)
    jac = np.array([r["sensitivity"] for rows in direct.values() for r in rows])
    rank = int(np.linalg.matrix_rank(jac))
    return dict(rank=rank, singular=np.linalg.svd(jac, compute_uv=False).tolist(),
                status="INDETERMINADO" if rank < 2 else "SEPARÁVEL_APENAS_NO_DESENHO_F1",
                max_difference={
                    g: max(abs(x["function"] - y["function"])
                           for x, y in zip(direct[g], coupled[g]))
                    for g in spec["drive"]
                })


def marker_contrasts(run, result):
    """Handling control after QC and opening by Scientist."""
    if result["blinded"] or not run["qc_passed"]:
        return []
    values = defaultdict(lambda: defaultdict(list))
    for r in run["readings"]:
        if r["model"] == "tissue" and r["time"] == 3 and r["status"] in ("ok", "zero"):
            animal = r["animal"]
            arm = result["allocation"][animal]
            values[r["batch"], arm][animal].append(r["value"])
    effects = []
    for batch in range(1, 7):
        arms = [values[batch, name] for name in ("glial", "veiculo")]
        if any(len(animals) != 4 for animals in arms):
            return []
        treatment, control = [fmean(map(fmean, animals.values())) for animals in arms]
        effects.append(treatment - control)
    return effects


def bench():
    # The receipt includes the protocol text and original engine hash.
    import subprocess
    import sys
    from retina_english import source
    child = subprocess.run(
        [sys.executable, "-E", "-s", "-c",
         "import json; from retina_origins.design import bench; print(json.dumps(bench()))"],
        cwd=source(), capture_output=True, text=True, check=True,
    )
    return json.loads(child.stdout)


def analyze():
    spec = json.loads((DATA / "design.json").read_bytes())
    return dict(evidence="F1", clinical_n=0, natural=identify(spec, False),
                intervention=identify(spec, True), bench=bench())
