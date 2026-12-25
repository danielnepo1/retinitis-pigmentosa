"""Processo isolado para uma gramática matemática finita, sem execução de texto."""

import ctypes as ct
import errno
import json
import math
import os
import resource
import socket
import sys


def restrict():
    # O filtro entra em vigor antes da leitura de qualquer byte da proposta.
    for limit, ceiling in (
        (resource.RLIMIT_AS, 128 << 20),
        (resource.RLIMIT_CPU, 2),
        (resource.RLIMIT_FSIZE, 0),
        (resource.RLIMIT_CORE, 0),
    ):
        resource.setrlimit(limit, (ceiling, ceiling))
    sec = ct.CDLL("libseccomp.so.2")
    resource.setrlimit(resource.RLIMIT_NOFILE, (3, 3))
    sec.seccomp_init.argtypes = [ct.c_uint32]
    sec.seccomp_init.restype = ct.c_void_p
    sec.seccomp_syscall_resolve_name.argtypes = [ct.c_char_p]
    sec.seccomp_rule_add.argtypes = [ct.c_void_p, ct.c_uint32, ct.c_int, ct.c_uint]
    sec.seccomp_load.argtypes = [ct.c_void_p]
    sec.seccomp_release.argtypes = [ct.c_void_p]
    if ct.CDLL(None).prctl(38, 1, 0, 0, 0):  # PR_SET_NO_NEW_PRIVS
        raise RuntimeError
    ctx = sec.seccomp_init(0x00050000 | errno.EPERM)  # SCMP_ACT_ERRNO
    if not ctx:
        raise RuntimeError
    try:
        for name in (
            b"read",
            b"write",
            b"exit",
            b"exit_group",
            b"rt_sigreturn",
            b"brk",
            b"mmap",
            b"munmap",
            b"mremap",
            b"futex",
            b"clock_gettime",
        ):
            number = sec.seccomp_syscall_resolve_name(name)
            if number < 0 or sec.seccomp_rule_add(ctx, 0x7FFF0000, number, 0):  # SCMP_ACT_ALLOW
                raise RuntimeError
        if sec.seccomp_load(ctx):
            raise RuntimeError
    finally:
        sec.seccomp_release(ctx)
    for probe in (lambda: os.open("/dev/null", os.O_RDONLY), socket.socket):
        try:
            probe()
        except PermissionError as error:
            if error.errno == errno.EPERM:
                continue
        raise RuntimeError


# Cada termo retorna um número adimensional. Os três primeiros crescem em [0,1].
TERMS = {
    "linear": lambda z: z,
    "square": lambda z: z * z,
    "saturating": lambda z: 2 * z / (1 + z),
    "transient": lambda z: 4 * z * (1 - z),
}


def mean(values):
    return math.fsum(values) / len(values)


def feature(shape, x, time):
    return TERMS[shape[0]](x) * TERMS[shape[1]](time / 4)


def predict(model, x, time):
    value = model["intercept"][str(time)] + model["slope"] * feature(model["shape"], x, time)
    if not -1e-12 <= value <= 1 + 1e-12:
        raise ValueError("valor fora da escala")
    return min(1.0, max(0.0, value))


def fit(shape, samples, xmax):
    """Inclinação comum com intercepto por instante. Um peso por intensidade e instante."""
    groups = {}
    for x, t, y in samples:
        groups.setdefault(t, []).append((feature(shape, x, t), y))
    centered, means = [], {}
    for t, pairs in groups.items():
        mx, my = mean([f for f, _ in pairs]), mean([v for _, v in pairs])
        means[t] = (mx, my)
        centered.extend((f - mx, v - my) for f, v in pairs)
    denom = math.fsum(u * u for u, _ in centered)
    if denom < 1e-12:
        raise ValueError("coeficiente não identificável")
    slope = math.fsum(u * v for u, v in centered) / denom
    model = {
        "shape": shape,
        "slope": slope,
        "intercept": {str(t): y - slope * x for t, (x, y) in means.items()},
        "xmax": xmax,
    }
    # Monotonicidade em x permite certificar os extremos para toda a faixa.
    for t in groups:
        predict(model, 0, t)
        predict(model, xmax, t)
    return model


def generate(samples, xmax):
    # A árvore inicial x·t sofre todas as substituições de um único ramo.
    root = ["linear", "linear"]
    mutants = []
    for branch in (0, 1):
        for term in TERMS:
            if term == "linear" or (term == "transient" and branch == 0):
                continue
            mutant = root.copy()
            mutant[branch] = term
            mutants.append(mutant)
    levels = sorted({x for x, _, _ in samples})
    catalog = []
    for shape in [root, *mutants]:
        row = dict(shape=shape, validation=None, loss=None, model=None)
        catalog.append(row)
        try:
            model = fit(shape, samples, xmax)
            if len(levels) >= 3:
                # Validação interna por intensidade inteira. Nenhum rótulo do teste chega aqui.
                errors = []
                for hold in levels:
                    fold = fit(shape, [s for s in samples if s[0] != hold], xmax)
                    errors.extend(abs(y - predict(fold, x, t)) for x, t, y in samples if x == hold)
                row["validation"] = mean(errors)
                row["loss"] = row["validation"] + 0.001 * sum(op != "linear" for op in shape)
            row["model"] = model
        except ValueError as exc:
            row["reason"] = str(exc)
    # Com dois níveis de treino, a transformação é fixada antes de observar o teste.
    if len(levels) < 3:
        chosen = catalog[2]  # saturação da intensidade
    else:
        chosen = min(catalog[1:], key=lambda r: math.inf if r["loss"] is None else r["loss"])
    return dict(
        selected=[catalog[0], chosen],
        trace=[{k: v for k, v in r.items() if k != "model"} for r in catalog],
    )


def run(request):
    if request["action"] == "fit":
        return generate(request["train"], request["xmax"])
    if request["action"] == "predict":
        model = request["model"]
        return [predict(model, x, t) for x, t in request["points"]]
    raise ValueError("ação inválida")


if __name__ == "__main__":
    try:
        restrict()
    except Exception:
        sys.exit(70)
    try:
        result = run(json.loads(sys.stdin.buffer.read(131073)))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except Exception:
        sys.exit(71)
